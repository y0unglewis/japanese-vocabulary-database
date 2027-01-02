"""Static and audio-signal checks, no Anki. Usage: python validate_v060.py --baseline | OUT.apkg
--baseline checks the v0.5.0 input. Needs numpy and ffmpeg."""
import hashlib, json, os, sqlite3, subprocess, sys, tempfile, zipfile
import numpy as np
import lock
import gen_audio as G
import gen_sentences as S
from common import C, FIELDS, rows
BASE = sys.argv[1] == '--baseline'
NEW = 'ocean-and-ember-jlpt-n4-v0.5.0.apkg' if BASE else sys.argv[1]
PREV = 'ocean-and-ember-jlpt-n4-v0.4.0.apkg' if BASE else 'ocean-and-ember-jlpt-n4-v0.5.0.apkg'
FIELD = 'expression_audio' if BASE else 'example_audio'
results = []
def check(name, ok, detail=''):
    results.append(bool(ok)); print('PASS' if ok else 'FAIL', name, detail)
h = lambda b: hashlib.sha256(b).hexdigest()
def load(path):
    z = zipfile.ZipFile(path); d = tempfile.mkdtemp(); z.extract('collection.anki21', d)
    db = sqlite3.connect(os.path.join(d, 'collection.anki21')); q = lambda s: db.execute(s).fetchall()
    media = json.loads(z.read('media'))
    return dict(z=z, crc=z.testzip() is None, integ=q('pragma integrity_check')[0][0],
        notes={r[1]: r for r in q('select id,guid,mid,mod,usn,tags,flds,sfld,csum,flags,data from notes')},
        cards=q('select * from cards order by id'), col=q('select * from col')[0], revlog=q('select count(*) from revlog')[0][0],
        media={n: h(z.read(k)) for k, n in media.items()}, entries=len(media))
new, prev = load(NEW), load(PREV); vocab = rows(); data = {r['guid']: r for r in vocab}; N = new['notes']; P = prev['notes']
F = lambda n: n[6].split('\x1f')
vman = G.load_manifest(); sman = {} if BASE else S.load_manifest()
want = {m['filename']: m['sha256'] for m in list(vman.values()) + list(sman.values())}
total = 668 if BASE else 1336
check('ZIP CRC and SQLite integrity_check', new['crc'] and new['integ'] == 'ok')
check('668 notes, 668 recognition cards, no review log', len(N) == len(new['cards']) == 668 and {c[3] for c in new['cards']} == {0} and new['revlog'] == 0)
check(f'{total} media entries equal their manifest hashes; none missing or extra', new['entries'] == len(new['media']) == total and new['media'] == want, len(new['media']))
check('all previous media byte-identical', all(new['media'].get(n) == s for n, s in prev['media'].items()), len(prev['media']))
check('card rows identical to the previous release', new['cards'] == prev['cards'])
check('note IDs, GUIDs, type, tags, flags, sort field, checksum identical', set(N) == set(P) == set(data) and all([N[g][i] for i in (0,2,5,7,8,9,10)] == [P[g][i] for i in (0,2,5,7,8,9,10)] for g in N))
check(f'only {FIELD} differs from the previous release', all([k for k, a, b in zip(FIELDS, F(P[g]), F(N[g])) if a != b] == [FIELD] for g in N))
check('all eight fields equal vocabulary.tsv' + (' (example_audio aside)' if BASE else ''), all(F(N[g])[:7] == [data[g][k] for k in FIELDS][:7] and (BASE or F(N[g]) == [data[g][k] for k in FIELDS]) for g in N))
check('note timestamps newer than previous release, usn -1', all(N[g][3] > P[g][3] and N[g][4] == -1 for g in N))
check('note type, templates and CSS identical', new['col'][9] == prev['col'][9])
lock.verify(data); check('example locks match all 668 pairs', set(lock.load()) == set(data))
if not BASE:
    check('each example_audio is a manual-play element for its own clip, no autoplay', all(F(N[g])[7] == S.tag(sman[g]['filename']) and 'autoplay' not in F(N[g])[7] for g in N))
    check('no [sound:] reference in example_audio', not any('[sound:' in F(N[g])[7] for g in N))
    bad, rate = [], []
    for m in sman.values():
        p = subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', os.path.join(S.AUDIO, m['filename']), '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True)
        if p.returncode or p.stderr: bad.append((m['no'], 'decode')); continue
        x = np.frombuffer(p.stdout, dtype='<f4'); i = np.nonzero(np.abs(x) > 10 ** (-45 / 20))[0]
        if len(i) < 2400: bad.append((m['no'], 'silent')); continue
        rms = 20 * np.log10(np.sqrt(np.mean(x[i] ** 2))); peak = 20 * np.log10(np.abs(x).max()); dur = len(x) / 24000
        morae = sum(c not in 'ァィゥェォャュョヮ 、' for c in m['phonemes']) or 1
        rate.append(((i[-1] - i[0]) / 24000 / morae, m['no']))
        why = [k for k, c in (('clipped', (np.abs(x) >= .999).any() or peak > -0.5), ('level', abs(rms + 20) > 2.5), ('duration', not 0.6 <= dur <= 20)) if c]
        if why: bad.append((m['no'], why, round(float(rms), 1), round(float(dur), 2)))
    check('all sentence clips decode, are audible, unclipped, level and of plausible length', not bad, bad[:8])
    med = float(np.median([r for r, _ in rate]))
    print(f'INFO seconds per mora: median {med:.3f}; listen to notes outside 0.7-1.4x:', [n for r, n in rate if not .7 * med <= r <= 1.4 * med][:30])
    with tempfile.TemporaryDirectory() as d:
        o = os.path.join(d, 'again.apkg'); subprocess.run([sys.executable, 'build_v060.py', o], check=True, capture_output=True)
        check('rebuild is byte-identical', open(o, 'rb').read() == open(NEW, 'rb').read())
print(f'{sum(results)}/{len(results)} passed; this script does not run Anki')
sys.exit(0 if all(results) else 1)
