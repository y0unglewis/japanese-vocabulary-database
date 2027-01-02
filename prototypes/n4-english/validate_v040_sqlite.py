"""Static v0.4.0 release checks without Anki. Usage: python validate_v040_sqlite.py OUT.apkg
Reads files directly. Does NOT import into Anki and does NOT test upgrade behaviour."""
import csv, hashlib, json, os, sqlite3, sys, tempfile, zipfile
import lock
from checks import marked, on_target
from common import C, FIELDS, rows
NEW, PREV = sys.argv[1], C['previous_release_apkg']
results = []
def check(name, ok, detail=''):
    results.append(bool(ok)); print('PASS' if ok else 'FAIL', name, detail)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def tsv(p): return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))
def load(path, member='collection.anki21'):
    z = zipfile.ZipFile(path); d = tempfile.mkdtemp(); z.extract(member, d)
    db = sqlite3.connect(os.path.join(d, member)); q = lambda s: db.execute(s).fetchall()
    return dict(z=z, crc=z.testzip() is None, integ=q('pragma integrity_check')[0][0],
        notes={r[1]: r for r in q('select id,guid,mid,mod,usn,tags,flds,sfld,csum,flags,data from notes order by id')},
        cards=q('select * from cards order by id'), col=q('select * from col'), revlog=q('select count(*) from revlog')[0][0],
        media=json.loads(z.read('media')))
new, prev, src, n5 = load(NEW), load(PREV), load(C['source_apkg'], 'collection.anki2'), load(C['n5_reference_apkg'])
vocab = rows(); data = {r['guid']: r for r in vocab}; corr = tsv('corrections.tsv'); queue = tsv('review_queue.tsv')
P = json.load(open('PROGRESS.json', encoding='utf-8')); N = new['notes']
F = lambda p, g: p['notes'][g][6].split('\x1f')
check('source and N5 reference SHA-256 as recorded', sha(C['source_apkg']) == C['source_sha256'] and sha(C['n5_reference_apkg']) == C['n5_reference_sha256'])
check('ZIP CRC and SQLite integrity_check', new['crc'] and new['integ'] == 'ok')
check('668 notes, 668 cards, all ord 0; no media, no review log', len(N) == len(new['cards']) == 668 and {c[3] for c in new['cards']} == {0} and new['media'] == {} and new['revlog'] == 0)
check('GUIDs equal TSV, original source and v0.3.0', set(N) == set(data) == set(src['notes']) == set(prev['notes']))
check('card rows identical to v0.3.0 (IDs, deck, scheduling, timestamps)', new['cards'] == prev['cards'])
check('recognition card IDs and note IDs identical to the original source', {(c[0], c[1]) for c in new['cards']} == {(c[0], c[1]) for c in src['cards'] if c[3] == 0})
check('collection row (note type, templates, CSS, decks) identical to v0.3.0', new['col'] == prev['col'])
check('other package members identical to v0.3.0', all(new['z'].read(n) == prev['z'].read(n) for n in ('meta', 'collection.anki2', 'media')))
keep = lambda n: (n[0], n[2], n[5], n[9], n[10])
check('note IDs, note type ID, tags, flags identical to v0.3.0; tags equal source', all(keep(N[g]) == keep(prev['notes'][g]) and N[g][5].strip() == src['notes'][g][5].strip() for g in N))
check('all eight fields equal vocabulary.tsv', all(F(new, g) == [data[g][k] for k in FIELDS] for g in N))
check('sort field and checksum match the expression on all notes', all(str(N[g][7]) == F(new, g)[0] and N[g][8] == int(hashlib.sha1(F(new, g)[0].encode()).hexdigest()[:8], 16) for g in N))
# corrections: replay the chain
first, last, chain = {}, {}, True
for c in corr:
    k = c['guid'], c['field']
    if k in last and c['old_value'] != last[k]: chain = False
    first.setdefault(k, c['old_value']); last[k] = c['new_value']
check('correction chains are continuous; no/guid/expression agree with the TSV', chain and all(vocab[int(c['no']) - 1]['guid'] == c['guid'] for c in corr))
check('every correction has a reason and evidence', all(c['reason'] and c['evidence'] for c in corr), len(corr))
check('every logged correction is in the package', all(F(new, g)[FIELDS.index(k)] == v for (g, k), v in last.items()))
delta = {(g, k) for g in N for k, a, b in zip(FIELDS, F(prev, g), F(new, g)) if a != b}
check('differences from v0.3.0 are exactly the logged corrections', delta == {k for k in last if first[k] != last[k]}, len(delta))
check('lexical fields equal source except logged corrections', all(F(new, g)[i] == last.get((g, k), src['notes'][g][6].split('\x1f')[i]) and
      first.get((g, k), src['notes'][g][6].split('\x1f')[i]) == src['notes'][g][6].split('\x1f')[i] for g in N for i, k in enumerate(FIELDS[:3])))
changed = {g for g in N if F(new, g) != F(prev, g)}
check('unchanged notes keep mod and usn', all(N[g][3:5] == prev['notes'][g][3:5] for g in N if g not in changed), f'{668 - len(changed)} unchanged')
check('changed notes have build_mod (newer than v0.3.0) and usn -1', all(N[g][3] == C['build_mod'] > prev['notes'][g][3] and N[g][4] == -1 for g in changed), f'{len(changed)} changed')
lock.verify(data)
check('example lock covers all 668 pairs and matches', set(lock.load()) == set(data) and len(data) == 668)
bad = [r['expression'] for r in vocab if not (marked(r['example_ja']) and marked(r['example_en']) and on_target(r))]
check('each sentence has one underline; Japanese underline matches the word', not bad, bad[:5])
check('Japanese sentences unique', len({r['example_ja'] for r in vocab}) == 668)
check('readings: none empty; する appears as a suffix only where the expression has it', all(r['reading'] and (not r['reading'].endswith('する') or r['expression'].endswith('する')) for r in vocab),
      [r['expression'] for r in vocab if not r['reading'] or (r['reading'].endswith('する') and not r['expression'].endswith('する'))][:5])
check('linguistic review complete: 668 reviewed, 0 pending', len(set(P['linguistic_review']['reviewed_guids'])) == 668 and not P['linguistic_review']['pending_guids'])
check('open review items refer to current values', all(q['guid'] in data and q['card_value'] == data[q['guid']]['sino_vietnamese'] for q in queue), f'{len(queue)} open')
ref = json.load(open('templates/notetype.json', encoding='utf-8'))
check('template and CSS files equal notetype.json', all(open('templates/' + f, encoding='utf-8', newline='').read() == t for f, t in
      (('front.html', ref['tmpls'][0]['qfmt']), ('back.html', ref['tmpls'][0]['afmt']), ('style.css', ref['css']))))
model = lambda p: {k: v for k, v in json.loads(p['col'][0][9])[str(C['note_type_id'])].items() if k not in ('usn', 'did')}
check('note type identical to accepted N5 v0.6.0', model(new) == model(n5))
check('no GUID shared with accepted N5 v0.6.0', not set(N) & set(n5['notes']), len(n5['notes']))
check('config names this release', C['version'] == '0.4.0' and os.path.basename(NEW) == C['output_apkg'])
ids = lambda p: ({n[0] for n in p['notes'].values()}, {c[0] for c in p['cards']})
print('INFO note IDs / card IDs colliding with N5:', len(ids(new)[0] & ids(n5)[0]), '/', len(ids(new)[1] & ids(n5)[1]))
print(f'{sum(results)}/{len(results)} passed; Anki import, reimport, upgrade and mixed-collection tests NOT RUN')
sys.exit(0 if all(results) else 1)
