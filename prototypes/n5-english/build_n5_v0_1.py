"""Build Ocean & Ember JLPT N5 v0.1 from the official open-anki-jlpt v0.3.0 package.
Usage: python build_n5.py SOURCE.apkg REPO_STYLE.css OUTPUT.apkg   (needs: pip install anki==26.11)"""
import sys, os, tempfile
from anki.collection import (Collection, ImportAnkiPackageRequest, ImportAnkiPackageOptions,
                             ExportAnkiPackageOptions, DeckIdLimit)

SRC, CSS, OUT = map(os.path.abspath, sys.argv[1:4])
MID, DECK = 2000494194, "Open Anki JLPT N5 Deck"
NEW_FIELDS = ["sino_vietnamese", "example_ja", "example_en", "expression_audio", "example_audio"]

FRONT = """<main class="card-body">
  <div class="headword" lang="ja">{{expression}}</div>
</main>"""

BACK = """<main class="card-body">
  <div class="headword" lang="ja">{{expression}}</div>
  {{#reading}}<div class="reading" lang="ja">{{reading}} {{^expression_audio}}{{tts ja_JP:reading}}{{/expression_audio}}</div>{{/reading}}
  {{#expression_audio}}<div class="audio">{{expression_audio}}</div>{{/expression_audio}}
  {{#sino_vietnamese}}<div class="sino" lang="vi">{{sino_vietnamese}}</div>{{/sino_vietnamese}}
  <div class="meanings"><div class="english" lang="en">{{meaning}}</div></div>
  {{#example_ja}}<section class="example">
    <div class="sentence" lang="ja">{{example_ja}} {{example_audio}}</div>
    <div class="english" lang="en">{{example_en}}</div>
  </section>{{/example_ja}}
</main>"""

EXTRA_CSS = """
/* English edition additions */
.card.nightMode, .card.night_mode { background: #071a2a; color: #f1f7fb; }
.meanings .english { color: #f1f7fb; }
.sino { color: #ffd0b2; letter-spacing: .04em; margin-top: .25rem; }
.example u { text-decoration-color: #ff9a62; text-decoration-thickness: 2px; text-underline-offset: 4px; }
"""

col = Collection(os.path.join(tempfile.mkdtemp(), "c.anki2"))
col.import_anki_package(ImportAnkiPackageRequest(package_path=SRC, options=ImportAnkiPackageOptions()))
nt = col.models.get(MID)
assert [f["name"] for f in nt["flds"]] == ["expression", "reading", "meaning"]
assert [t["name"] for t in nt["tmpls"]] == ["JLPT JP to EN", "JLPT EN to JP"]
before = {n: (col.get_note(n).guid, col.get_note(n).fields[:3], col.get_note(n).tags) for n in col.find_notes("")}
cards_before = set(col.db.list("select id from cards where ord=0"))

nt["name"] = "Ocean & Ember JLPT"
for name in NEW_FIELDS:
    col.models.add_field(nt, col.models.new_field(name))
col.models.remove_template(nt, nt["tmpls"][1])
nt["tmpls"][0]["qfmt"], nt["tmpls"][0]["afmt"] = FRONT, BACK
nt["css"] = open(CSS, encoding="utf-8").read() + EXTRA_CSS
col.models.update_dict(nt)

notes = [col.get_note(n) for n in sorted(before)]
col.update_notes(notes)
col.db.execute("update notes set mod=?, usn=-1", int(__import__("time").time()))

assert {n: (col.get_note(n).guid, col.get_note(n).fields[:3], col.get_note(n).tags) for n in before} == before
assert set(col.db.list("select id from cards")) == cards_before
col.export_anki_package(out_path=OUT, limit=DeckIdLimit(col.decks.id_for_name(DECK)),
    options=ExportAnkiPackageOptions(with_scheduling=False, with_deck_configs=False, with_media=True, legacy=True))
col.close()
print("built", OUT)
