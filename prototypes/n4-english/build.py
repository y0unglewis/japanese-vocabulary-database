"""Build the release: original source APKG + N5 v0.6.0 note type (templates/notetype.json) + vocabulary.tsv.
Usage: python build.py [OUT.apkg]
Enrichment cells are written only when filled. Audio files are taken from audio/ and audio_sentences/.
Release later versions with a higher build_mod in config.json, or 'Update notes: If newer' will skip them."""
import csv, sqlite3, sys, lock
from common import *
from anki.collection import ExportAnkiPackageOptions, DeckIdLimit
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else C['output_apkg'])
data = rows(); lock.verify({r['guid']: r for r in data}); byguid = {r['guid']: r for r in data}
ref = json.load(open('templates/notetype.json', encoding='utf-8'))
for name, text in (('front.html', ref['tmpls'][0]['qfmt']), ('back.html', ref['tmpls'][0]['afmt']), ('style.css', ref['css'])):
    assert open('templates/' + name, encoding='utf-8', newline='').read() == text, name + ' differs from notetype.json'
assert [f['name'] for f in ref['flds']] == FIELDS and len(ref['tmpls']) == 1 and ref['id'] == MID

col = fresh(); imp(col, C['source_apkg'])
assert col.note_count() == C['notes'] and col.card_count() == C['source_cards']
nt = col.models.get(MID)
assert [f['name'] for f in nt['flds']] == LEXICAL and [t['name'] for t in nt['tmpls']] == ['JLPT JP to EN', 'JLPT EN to JP']
for name in ENRICH:
    col.models.add_field(nt, col.models.new_field(name))
col.models.remove_template(nt, nt['tmpls'][1])
col.models.update_dict(nt)
nt = col.models.get(MID)
keep_did = col.decks.id_for_name(C['deck_name'])
col.models.update_dict(dict(ref, usn=nt['usn'], did=nt.get('did')))     # exact N5 names, field IDs, template, CSS

notes = [col.get_note(n) for n in col.find_notes('')]
assert {n.guid for n in notes} == set(byguid), 'TSV and source GUIDs differ'
fixes = {}
if os.path.exists('corrections.tsv'):      # lexical fields may differ from the source only as logged there
    for c in csv.DictReader(open('corrections.tsv', encoding='utf-8'), delimiter='\t'):
        k = c['guid'], c['field']; fixes[k] = (fixes.get(k, (c['old_value'],))[0], c['new_value'])
for n in notes:
    r = byguid[n.guid]
    for k in LEXICAL:
        old, new = fixes.get((n.guid, k), (n[k], n[k]))
        assert n[k] == old and r[k] == new, 'unlogged lexical change: ' + n.guid
        n[k] = r[k]
    for k in ENRICH:
        if r[k]: n[k] = r[k]
    for k, folder in (('expression_audio', 'audio'), ('example_audio', 'audio_sentences')):
        for name in re.findall(r'(?:\[sound:|src=")([^\]"]+\.mp3)', r[k]):
            assert name.startswith(C['audio_prefix' if k == 'expression_audio' else 'sentence_audio_prefix']), name
            assert col.media.write_data(name, open(os.path.join(folder, name), 'rb').read()) == name
col.update_notes(notes)
if any(r['expression_audio'] or r['example_audio'] for r in data):     # VOICEVOX requires credit
    deck = col.decks.get(col.decks.id_for_name(C['deck_name']))
    credit = '<p style="text-align:center">Audio: VOICEVOX:四国めたん</p>'
    if credit not in deck['desc']:
        deck['desc'] += credit; col.decks.save(deck)
# fixed timestamps and the source deck ID make rebuilds reproducible
col.db.execute('update notes set mod=?, usn=-1', C['base_mod'])   # unenriched notes keep the v0.1.0 time, so local edits survive
with tempfile.TemporaryDirectory() as d:
    zipfile.ZipFile(C['previous_release_apkg']).extract('collection.anki21', d)
    db = sqlite3.connect(os.path.join(d, 'collection.anki21')); prev = {g: (f, m) for g, f, m in db.execute('select guid,flds,mod from notes')}; db.close()
for guid, flds, nid in col.db.all('select guid,flds,id from notes'):
    old = prev[guid]
    col.db.execute('update notes set mod=? where id=?', old[1] if old[0] == flds else C['build_mod'], nid)
col.db.execute('update cards set mod=?, usn=-1, did=?', C['build_mod'], C['deck_id'])
col.db.execute('update decks set id=?, mtime_secs=? where id=?', C['deck_id'], C['build_mod'], keep_did)
col.db.execute('update notetypes set mtime_secs=? where id=?', ref['mod'], MID)
path = col.path; col.close()
from anki.collection import Collection
col = Collection(path)                                                   # reload caches
col.export_anki_package(out_path=OUT, limit=DeckIdLimit(C['deck_id']),
    options=ExportAnkiPackageOptions(with_scheduling=False, with_deck_configs=False, with_media=True, legacy=True))
col.close()
print('built', OUT)
