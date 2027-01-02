"""v0.6.0 = v0.5.0 APKG + sentence audio. Stdlib only and byte-reproducible.
Usage: python build_v060.py [OUT.apkg]   (config.json must already name v0.6.0; see run_v060.py)
Only example_audio may differ from v0.5.0. Vocabulary media are copied byte for byte from the v0.5.0 package."""
import hashlib, json, os, sqlite3, sys, tempfile, zipfile
import lock
import gen_sentences as S
from common import C, FIELDS, rows
assert C['version'] == '0.6.0' and C['previous_release_apkg'].endswith('v0.5.0.apkg')
OUT = sys.argv[1] if len(sys.argv) > 1 else C['output_apkg']
OLD_CREDIT, NEW_CREDIT = 'Vocabulary audio: VOICEVOX:', 'Vocabulary and sentence audio: VOICEVOX:'
data = rows(); by = {r['guid']: r for r in data}; lock.verify(by); man = S.load_manifest()
assert len(man) == C['notes'] and all(S.valid(man[g]) and by[g]['example_audio'] == S.tag(man[g]['filename']) for g in by), 'sentence audio incomplete: run --finalize'
names = [man[r['guid']]['filename'] for r in data]
assert len(set(names)) == C['notes'] and all(n.startswith(C['sentence_audio_prefix']) for n in names)
def put(z, name, body, method=zipfile.ZIP_STORED):
    i = zipfile.ZipInfo(name, (2027, 1, 1, 0, 0, 0)); i.compress_type = method; i.external_attr = 0o644 << 16; z.writestr(i, body)
with tempfile.TemporaryDirectory() as d, zipfile.ZipFile(C['previous_release_apkg']) as zin:
    db = os.path.join(d, 'c'); open(db, 'wb').write(zin.read('collection.anki21')); c = sqlite3.connect(db)
    notes = c.execute('select id,guid,flds,mod from notes order by id').fetchall()
    assert {n[1] for n in notes} == set(by) and C['build_mod'] > max(n[3] for n in notes)
    for nid, g, flds, _ in notes:
        old, new = flds.split('\x1f'), [by[g][k] for k in FIELDS]
        assert [k for k, a, b in zip(FIELDS, old, new) if a != b] == ['example_audio'], ('unexpected change', g)
        c.execute('update notes set flds=?, mod=?, usn=-1 where id=?', ('\x1f'.join(new), C['build_mod'], nid))
    decks = json.loads(c.execute('select decks from col').fetchone()[0]); deck = decks[str(C['deck_id'])]
    assert deck['desc'].count(OLD_CREDIT) == 1
    deck.update(desc=deck['desc'].replace(OLD_CREDIT, NEW_CREDIT), mod=C['build_mod'], usn=-1)
    c.execute('update col set decks=?', (json.dumps(decks, ensure_ascii=False),))
    c.commit(); c.close()
    media = json.loads(zin.read('media')); first = len(media)
    assert first == C['notes'] and sorted(media, key=int) == [str(i) for i in range(first)]
    with zipfile.ZipFile(OUT, 'w') as zout:
        put(zout, 'meta', zin.read('meta'))
        put(zout, 'collection.anki21', open(db, 'rb').read(), zipfile.ZIP_DEFLATED)
        put(zout, 'collection.anki2', zin.read('collection.anki2'), zipfile.ZIP_DEFLATED)
        put(zout, 'media', json.dumps({**media, **{str(first + i): n for i, n in enumerate(names)}}))
        for i in range(first): put(zout, str(i), zin.read(str(i)))
        for i, n in enumerate(names): put(zout, str(first + i), open(os.path.join(S.AUDIO, n), 'rb').read())
print('built', OUT, '| notes', len(notes), '| media', first + len(names))
