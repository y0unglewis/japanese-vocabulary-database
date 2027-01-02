"""Stdlib replacement for build.py when the anki library is missing.
Usage: python build_sqlite.py PREVIOUS.apkg OUT.apkg MOD
Writes example_ja / example_en into notes of the previous build. Changed notes get mod=MOD and usn=-1;
unchanged notes, cards, note type, deck, media and the other ZIP members are copied as they were."""
import os, sqlite3, sys, tempfile, zipfile
import lock
from common import FIELDS, rows
SRC, OUT, MOD = sys.argv[1], sys.argv[2], int(sys.argv[3])
data = {r['guid']: r for r in rows()}; lock.verify(data)
revised = {l.split('\t')[0] for l in open('example_revisions.tsv', encoding='utf-8')} if os.path.exists('example_revisions.tsv') else set()
with tempfile.TemporaryDirectory() as d, zipfile.ZipFile(SRC) as zin:
    db = os.path.join(d, 'collection.anki21'); open(db, 'wb').write(zin.read('collection.anki21'))
    c = sqlite3.connect(db)
    notes = c.execute('select id,guid,flds,mod from notes').fetchall()
    assert {n[1] for n in notes} == set(data), 'TSV and package GUIDs differ'
    assert MOD > max(n[3] for n in notes)
    changed = 0
    for nid, g, flds, _ in notes:
        f = flds.split('\x1f'); r = data[g]
        assert len(f) == 8 and all(f[i] == r[k] for i, k in enumerate(FIELDS) if k not in ('example_ja', 'example_en'))
        new = f[:4] + [r['example_ja'], r['example_en']] + f[6:]
        assert g in revised or not any(f[i] and f[i] != new[i] for i in (4, 5)), 'would replace a shipped sentence'
        if new != f:     # first field unchanged, so sfld and csum stay valid
            c.execute('update notes set flds=?, mod=?, usn=-1 where id=?', ('\x1f'.join(new), MOD, nid)); changed += 1
    c.commit(); c.close()
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as zout:
        for i in zin.infolist():
            zout.writestr(i, open(db, 'rb').read() if i.filename == 'collection.anki21' else zin.read(i.filename))
print('built', OUT, 'notes changed:', changed)
