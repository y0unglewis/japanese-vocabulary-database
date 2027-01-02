"""Decode every vocabulary MP3 with ffmpeg and compare level, peak and timing with accepted N5 v0.6.0.
Usage: python validate_audio.py   (writes audio_qa.tsv; exit 1 on any failure)"""
import csv, json, subprocess, sys, zipfile, tempfile, os
import numpy as np
import gen_audio as g
def stats(path):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True)
    assert p.returncode == 0 and not p.stderr, p.stderr[:200]
    x = np.frombuffer(p.stdout, dtype='<f4'); loud = x[np.abs(x) > 10 ** (-45 / 20)]
    idx = np.nonzero(np.abs(x) > 10 ** (-45 / 20))[0]
    return dict(dur=len(x) / 24000, peak=20 * np.log10(np.abs(x).max()), rms=20 * np.log10(np.sqrt(np.mean(loud ** 2))),
                voiced=(idx[-1] - idx[0]) / 24000, clipped=int((np.abs(x) >= 0.999).sum()))
def pct(v): return [round(float(np.percentile(v, q)), 2) for q in (0, 1, 50, 99, 100)]
n5 = []
z = zipfile.ZipFile('ref_n5/ocean-and-ember-jlpt-n5-v0.6.0.apkg'); inv = {v: k for k, v in json.loads(z.read('media')).items()}
with tempfile.TemporaryDirectory() as d:
    for r in csv.DictReader(open('ref_n5/vocabulary.tsv', encoding='utf-8'), delimiter='\t'):
        p = os.path.join(d, 'a.mp3'); open(p, 'wb').write(z.read(inv[r['expression_audio'][7:-1]])); n5.append(stats(p))
man, rows, out, bad = g.load_manifest(), g.notes(), [], []
for r in rows:
    m = man[r['guid']]; assert g.valid(m) and m['filename'] == g.filename(r), r['expression']
    s = stats(os.path.join('audio', m['filename']))
    morae = sum(1 for c in m['phonemes'] if c not in 'ァィゥェォャュョヮ /')
    s.update(no=int(m['no']), expression=r['expression'], phonemes=m['phonemes'], per_mora=s['voiced'] / morae)
    out.append(s)
    why = [k for k, c in (('clip', s['clipped'] or s['peak'] > -0.5), ('level', abs(s['rms'] + 20) > 2.5),
                          ('silent', s['voiced'] < 0.05), ('duration', not 0.25 <= s['dur'] <= 5)) if c]
    if why: bad.append((s['no'], s['expression'], why, round(s['rms'], 1), round(s['peak'], 1), round(s['dur'], 2)))
assert set(os.listdir('audio')) == {m['filename'] for m in man.values()}, 'missing or orphaned files'
with open('audio_qa.tsv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, ['no', 'expression', 'phonemes', 'dur', 'voiced', 'per_mora', 'rms', 'peak', 'clipped'], delimiter='\t', lineterminator='\n')
    w.writeheader(); w.writerows({k: round(float(v), 3) if isinstance(v, (float, np.floating)) else v for k, v in s.items()} for s in out)
for k in ('dur', 'per_mora', 'rms', 'peak'):
    print(f'{k:9} N4 min/p1/med/p99/max {pct([s[k] for s in out])}  N5 {pct([s[k] if k != "per_mora" else 0 for s in n5]) if k != "per_mora" else "-"}')
print('decoded', len(out), '| failures', len(bad))
for b in bad: print(b)
sys.exit(1 if bad else 0)
