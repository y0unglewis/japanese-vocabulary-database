"""v0.5.0 = v0.4.0 APKG + vocabulary audio. Stdlib only and byte-reproducible.
Usage: python build_v050.py [OUT.apkg]
Only expression_audio may differ from v0.4.0. Cards, IDs, note type, templates and CSS are copied untouched."""
import hashlib, json, os, sqlite3, sys, tempfile, zipfile
import lock
from common import C, FIELDS, rows
OUT = sys.argv[1] if len(sys.argv) > 1 else C['output_apkg']
CREDIT = '<p style="text-align:center">Vocabulary audio: VOICEVOX:四国めたん</p>'
data = rows(); byguid = {r['guid']: r for r in data}; lock.verify(byguid)
names = [r['expression_audio'][len('[sound:'):-1] for r in data]
assert len(set(names)) == C['notes'] and all(n.startswith(C['audio_prefix']) and os.path.getsize('audio/' + n) for n in names)
def put(z, name, body, method=zipfile.ZIP_STORED):
    i = zipfile.ZipInfo(name, (2027, 1, 1, 0, 0, 0)); i.compress_type = method; i.external_attr = 0o644 << 16; z.writestr(i, body)
with tempfile.TemporaryDirectory() as d, zipfile.ZipFile(C['previous_release_apkg']) as zin:
    db = os.path.join(d, 'c'); open(db, 'wb').write(zin.read('collection.anki21')); c = sqlite3.connect(db)
    notes = c.execute('select id,guid,flds,mod from notes order by id').fetchall()
    assert {n[1] for n in notes} == set(byguid) and C['build_mod'] > max(n[3] for n in notes)
    for nid, g, flds, _ in notes:
        old, new = flds.split('\x1f'), [byguid[g][k] for k in FIELDS]
        assert [k for k, a, b in zip(FIELDS, old, new) if a != b] == ['expression_audio'], ('unexpected change', g)
        c.execute('update notes set flds=?, mod=?, usn=-1 where id=?', ('\x1f'.join(new), C['build_mod'], nid))
    decks = json.loads(c.execute('select decks from col').fetchone()[0]); deck = decks[str(C['deck_id'])]
    deck['desc'] += CREDIT; deck['mod'] = C['build_mod']; deck['usn'] = -1
    c.execute('update col set decks=?', (json.dumps(decks, ensure_ascii=False),))
    c.commit(); c.close()
    with zipfile.ZipFile(OUT, 'w') as zout:
        put(zout, 'meta', zin.read('meta'))
        put(zout, 'collection.anki21', open(db, 'rb').read(), zipfile.ZIP_DEFLATED)
        put(zout, 'collection.anki2', zin.read('collection.anki2'), zipfile.ZIP_DEFLATED)
        put(zout, 'media', json.dumps({str(i): n for i, n in enumerate(names)}))
        for i, n in enumerate(names): put(zout, str(i), open('audio/' + n, 'rb').read())
print('built', OUT, '| notes', len(notes), '| media', len(names))
