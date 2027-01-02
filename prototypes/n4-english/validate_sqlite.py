"""Static release checks without Anki. Usage: python validate_sqlite.py OUT.apkg
These read the files directly. They do NOT import the package into Anki or test upgrade behaviour."""
import csv, hashlib, json, os, sqlite3, sys, tempfile, zipfile
import lock
from checks import marked, on_target
from common import C, FIELDS, COLS, rows
NEW = sys.argv[1]; BASE = 'ocean-and-ember-jlpt-n4-v0.3.0-partial-100.apkg'; REL = C['previous_release_apkg']
results = []
def check(name, ok, detail=''):
    results.append(bool(ok)); print('PASS' if ok else 'FAIL', name, detail)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def load(path):
    z = zipfile.ZipFile(path); d = tempfile.mkdtemp(); z.extract('collection.anki21', d)
    db = sqlite3.connect(os.path.join(d, 'collection.anki21'))
    q = lambda s: db.execute(s).fetchall()
    return dict(z=z, crc=z.testzip() is None, integ=q('pragma integrity_check')[0][0],
        notes={r[1]: r for r in q('select id,guid,mid,mod,usn,tags,flds,sfld,csum,flags,data from notes')},
        cards=q('select * from cards order by id'), col=q('select * from col'), revlog=q('select count(*) from revlog')[0][0],
        media=json.loads(z.read('media')))
new, base, rel = load(NEW), load(BASE), load(REL)
data = {r['guid']: r for r in rows()}
old = {r['guid']: r for r in csv.DictReader(open('baseline/vocabulary-partial-100.tsv', encoding='utf-8'), delimiter='\t')}
P = json.load(open('PROGRESS.json', encoding='utf-8')); ex = P['examples']
F = lambda p, g: p['notes'][g][6].split('\x1f')
N = new['notes']
check('source and N5 reference SHA-256 as recorded', sha(C['source_apkg']) == C['source_sha256'] and sha(C['n5_reference_apkg']) == C['n5_reference_sha256'])
check('ZIP CRC and SQLite integrity_check', new['crc'] and new['integ'] == 'ok')
check('668 notes, 668 cards, all ord 0; no media, no review log', len(N) == len(new['cards']) == 668 and {c[3] for c in new['cards']} == {0}
      and new['media'] == {} and new['revlog'] == 0)
check('GUIDs equal TSV, partial-100 and v0.2.0', set(N) == set(data) == set(base['notes']) == set(rel['notes']))
check('card rows identical to partial-100 (IDs, deck, scheduling, timestamps)', new['cards'] == base['cards'])
strip = lambda cs: [c[:4] + c[6:] for c in cs]     # without mod, usn
check('card IDs, note links, deck and scheduling columns identical to v0.2.0', strip(new['cards']) == strip(rel['cards']))
check('collection row (note type, templates, CSS, decks) identical to partial-100', new['col'] == base['col'])
check('other package members identical to partial-100', all(new['z'].read(n) == base['z'].read(n) for n in ('meta', 'collection.anki2', 'media')))
keep = lambda n: (n[0], n[2], n[5], n[7], n[8], n[9], n[10])
check('note IDs, note type ID, tags, sort field, checksum identical to v0.2.0', all(keep(N[g]) == keep(rel['notes'][g]) for g in N))
check('all eight fields equal vocabulary.tsv', all(F(new, g) == [data[g][k] for k in FIELDS] for g in N))
check('non-example fields identical to v0.2.0', all(F(new, g)[:4] + F(new, g)[6:] == F(rel, g)[:4] + F(rel, g)[6:] for g in N))
check('non-example TSV columns identical to partial-100', all(data[g][k] == old[g][k] for g in data for k in COLS if k not in ('example_ja', 'example_en')))
first = [g for g in old if old[g]['example_ja']]
check('the 100 accepted example pairs unchanged', len(first) == 100 and all((data[g]['example_ja'], data[g]['example_en']) == (old[g]['example_ja'], old[g]['example_en']) for g in first))
same = [g for g in N if F(new, g) == F(base, g)]; diff = [g for g in N if g not in same]
check('unchanged notes keep their timestamp', all(N[g][3:5] == base['notes'][g][3:5] for g in same), f'{len(same)} unchanged')
check('updated notes have a newer timestamp and usn -1', all(N[g][3] > base['notes'][g][3] and N[g][4] == -1 for g in diff), f'{len(diff)} updated')
lock.verify(data)
done = [g for g in data if data[g]['example_ja']]
check('lock covers exactly the completed pairs', set(lock.load()) == set(done) == set(ex['processed_guids']), len(done))
bad = [data[g]['expression'] for g in done if not (marked(data[g]['example_ja']) and marked(data[g]['example_en']) and on_target(data[g]))]
check('each sentence has one underline; Japanese underline matches the word', not bad, bad[:5])
check('Japanese sentences unique', len({data[g]['example_ja'] for g in done}) == len(done))
held, pend = set(ex.get('held_guids', [])), set(ex['pending_guids'])
check('completed + held + pending = 668, disjoint', len(done) + len(held) + len(pend) == 668 and set(done) | held | pend == set(data))
n5 = load(C['n5_reference_apkg'])
check('no GUID shared with accepted N5 v0.6.0', not set(N) & set(n5['notes']))
model = lambda p: {k: v for k, v in json.loads(p['col'][0][9])[str(C['note_type_id'])].items() if k not in ('usn', 'did')}
check('note type identical to accepted N5 v0.6.0', model(new) == model(n5))
print(f'INFO completed {len(done)}, held {len(held)}, pending {len(pend)}')
print(f'{sum(results)}/{len(results)} passed; Anki import and upgrade tests NOT RUN')
sys.exit(0 if all(results) else 1)
