"""Build an Ocean & Ember N5 release: write vocabulary.tsv enrichment into the base package, matched by GUID.
Usage: python build_n5.py base/<previous release>.apkg vocabulary.tsv OUT.apkg   (pip install anki==26.11)
Note type, templates, CSS, GUIDs and cards are never touched; changes to expression/reading/meaning are those in corrections.tsv. Empty TSV cells are skipped.
MP3s referenced by expression_audio / example_audio are taken from audio/ and audio_sentences/ (checked against their manifests); the voice credit
is added to the deck description. example_audio is an <audio controls> element, not [sound:], so Anki never autoplays it."""
import csv, hashlib, os, re, sys, tempfile
import lock
from anki.collection import (Collection, ImportAnkiPackageRequest, ImportAnkiPackageOptions,
                             ExportAnkiPackageOptions, DeckIdLimit)
SRC, TSV, OUT = map(os.path.abspath, sys.argv[1:4])
MID, DECK = 2000494194, "Open Anki JLPT N5 Deck"
OLD_CREDIT = "<p style=\"text-align:center\">Vocabulary audio: VOICEVOX:四国めたん</p>"
CREDIT = "<p style=\"text-align:center\">Vocabulary and sentence audio: VOICEVOX:四国めたん</p>"
ENRICH = ["sino_vietnamese", "example_ja", "example_en", "expression_audio", "example_audio"]
rows = {r["guid"]: r for r in csv.DictReader(open(TSV, encoding="utf-8"), delimiter="\t")}
lock.verify(rows)
col = Collection(os.path.join(tempfile.mkdtemp(), "c.anki2"))
col.import_anki_package(ImportAnkiPackageRequest(package_path=SRC, options=ImportAnkiPackageOptions()))
assert [f["name"] for f in col.models.get(MID)["flds"]] == ["expression", "reading", "meaning"] + ENRICH
notes = [col.get_note(n) for n in col.find_notes("")]
assert {n.guid for n in notes} == set(rows), "TSV and package GUIDs differ"
last = col.db.scalar("select max(mod) from notes")
changed = []
for n in notes:
    r = rows[n.guid]
    new = {k: r[k] for k in ["expression", "reading", "meaning"] + ENRICH if r[k] and r[k] != n[k]}
    for k, v in new.items():
        n[k] = v
    if new:
        changed.append(n)
col.update_notes(changed)
for field, folder, manifest, pattern in (("expression_audio", "audio", "audio_manifest.tsv", r"\[sound:(oe5_[0-9a-f]+\.mp3)\]"),
                                         ("example_audio", "audio_sentences", "sentence_manifest.tsv", r'<audio controls [^<>]*src="(oe6s_[0-9a-f]+\.mp3)"></audio>')):
    man = {m["filename"]: m for m in csv.DictReader(open(manifest, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)}
    for r in rows.values():
        name = re.fullmatch(pattern, r[field]).group(1)
        data = open(os.path.join(folder, name), "rb").read()
        assert hashlib.sha256(data).hexdigest() == man[name]["sha256"], "audio differs from manifest: " + name
        assert col.media.write_data(name, data) == name
deck = col.decks.get(col.decks.id_for_name(DECK))
if CREDIT not in deck["desc"]:
    deck["desc"] = deck["desc"].replace(OLD_CREDIT, "") + CREDIT; col.decks.save(deck)
assert not changed or col.db.scalar("select min(mod) from notes where usn=-1 and id in (%s)" % ",".join(str(n.id) for n in changed)) > last
col.export_anki_package(out_path=OUT, limit=DeckIdLimit(col.decks.id_for_name(DECK)),
    options=ExportAnkiPackageOptions(with_scheduling=False, with_deck_configs=False, with_media=True, legacy=True))
col.close()
print("built", OUT, "notes changed:", len(changed))
