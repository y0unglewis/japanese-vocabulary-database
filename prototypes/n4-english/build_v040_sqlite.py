"""Stdlib build of v0.4.0 when the anki library is missing.
Usage: python build_v040_sqlite.py PREVIOUS.apkg OUT.apkg MOD
Applies vocabulary.tsv to the previous release. Every changed field must be logged in corrections.tsv.
Changed notes get mod=MOD, usn=-1 and a fresh sort field/checksum; everything else is copied as it was."""
import csv, hashlib, os, sqlite3, sys, tempfile, zipfile
import lock
from common import FIELDS, rows
SRC, OUT, MOD = sys.argv[1], sys.argv[2], int(sys.argv[3])
data = {r['guid']: r for r in rows()}; lock.verify(data)
fixes = {}
for c in csv.DictReader(open('corrections.tsv', encoding='utf-8'), delimiter='\t'):
    k = c['guid'], c['field']; fixes[k] = (fixes.get(k, (c['old_value'],))[0], c['new_value'])
with tempfile.TemporaryDirectory() as d, zipfile.ZipFile(SRC) as zin:
    db = os.path.join(d, 'collection.anki21'); open(db, 'wb').write(zin.read('collection.anki21'))
    c = sqlite3.connect(db)
    notes = c.execute('select id,guid,flds,mod from notes order by id').fetchall()
    assert {n[1] for n in notes} == set(data), 'TSV and package GUIDs differ'
    assert MOD > max(n[3] for n in notes)
    changed, seen = 0, set()
    for nid, g, flds, _ in notes:
        old = flds.split('\x1f'); new = [data[g][k] for k in FIELDS]
        for k, a, b in zip(FIELDS, old, new):
            if a != b:
                assert fixes.get((g, k)) == (a, b), ('unlogged change', g, k, a, b); seen.add((g, k))
        if new != old:
            # the three first fields used here are plain text, so sort field = field and csum = sha1 of it
            assert not set('<>&[') & set(new[0])
            c.execute('update notes set flds=?, sfld=?, csum=?, mod=?, usn=-1 where id=?',
                      ('\x1f'.join(new), new[0], int(hashlib.sha1(new[0].encode()).hexdigest()[:8], 16), MOD, nid)); changed += 1
    assert seen == {k for k, (a, b) in fixes.items() if a != b}, 'logged correction not applied'
    c.commit(); c.close()
    with zipfile.ZipFile(OUT, 'w') as zout:
        for i in zin.infolist():
            zout.writestr(i, open(db, 'rb').read() if i.filename == 'collection.anki21' else zin.read(i.filename))
print('built', OUT, '| notes changed:', changed, '| field changes:', len(seen))
