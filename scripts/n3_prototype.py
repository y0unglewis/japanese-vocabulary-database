"""Export the AI-reviewed Ocean & Ember N3 prototype as GUID-keyed Anki TSV."""

import csv
from html import escape
from pathlib import Path


NOTE_TYPE = "Ocean & Ember N3 Prototype"
DECK = "JLPT N3 Ocean & Ember Prototype"
PROTOTYPE_SIZE = 50
FIELDS = ("Expression", "Reading", "English", "Vietnamese", "POS", "VerbGroup", "Transitivity",
          "ExampleJA", "ExampleEN", "ExampleVI", "Usage", "Source", "KanaOptIn")
TSV_FIELDS = FIELDS[:-1]
REQUIRED_SEED_FIELDS = {"SourceRow", *TSV_FIELDS[:-1]}


def make_prototype(seed: Path, entries: list[dict], reconciliation: list[dict]) -> list[dict]:
    senses = {sense["sense_id"]: sense for entry in entries for sense in entry["senses"]}
    row_to_sense = {row["row_id"]: senses[row["sense_id"]] for row in reconciliation}
    with seed.open(encoding="utf-8", newline="") as stream:
        cards = list(csv.DictReader(stream, delimiter="\t", strict=True))
    pairs, guids = set(), set()
    output = []
    for card in cards:
        if set(card) != REQUIRED_SEED_FIELDS or any(value is None for value in card.values()):
            raise ValueError("Prototype seed columns differ from the documented note model")
        if any(not card[field].strip() for field in REQUIRED_SEED_FIELDS - {"VerbGroup", "Transitivity"}):
            raise ValueError("Prototype vocabulary, meaning and example fields must be present")
        verb = bool({part.strip() for part in card["POS"].split(",")} & {"verb", "suru-verb"})
        missing_verb_metadata = verb and (not card["VerbGroup"] or not card["Transitivity"])
        if (card["VerbGroup"] not in {"", "ichidan", "godan", "irregular"}
                or card["Transitivity"] not in {"", "transitive", "intransitive", "both"}
                or missing_verb_metadata):
            raise ValueError(f"Prototype verb metadata missing or invalid: {card['SourceRow']}")
        sense = row_to_sense[card["SourceRow"]]
        claim = next(item for item in sense["source_claims"] if item["row_id"] == card["SourceRow"])
        pair = card["Expression"], card["Reading"]
        if pair != (claim["original_expression"], claim["original_reading"]) or pair in pairs or sense["anki_guid"] in guids:
            raise ValueError(f"Prototype form, reading or note identity does not reconcile: {pair}")
        pairs.add(pair)
        guids.add(sense["anki_guid"])
        provenance = next(ref for ref in sense["source_refs"] if ref["row_id"] == card["SourceRow"])
        output.append({**card, "Source": f"{provenance['source_id']} · {provenance['url']}", "KanaOptIn": "",
                       "entry_id": sense["entry_id"], "sense_id": sense["sense_id"], "anki_guid": sense["anki_guid"],
                       "frequency": sense["frequency"], "priority": sense["priority"],
                       "provenance": provenance, "example_provenance": "original_ai_authored_for_this_prototype",
                       "review_status": "ai_reviewed", "human_reviewed": False})
    if len(output) != PROTOTYPE_SIZE:
        raise ValueError(f"Expected {PROTOTYPE_SIZE} prototype notes, found {len(output)}")
    return sorted(output, key=lambda item: (item["frequency"]["rank"] if item["frequency"] else float("inf"),
                                             item["anki_guid"]))


def export_tsv(path: Path, cards: list[dict]) -> None:
    # An unmapped field preserves the learner's local Kana opt-in on TSV updates.
    names = ("GUID", *TSV_FIELDS, "Tags")
    headers = ["#separator:Tab", "#html:true", f"#notetype:{NOTE_TYPE}", f"#deck:{DECK}",
               "#guid column:1", f"#tags column:{len(names)}", "#columns:" + "\t".join(names)]
    with path.open("w", encoding="utf-8", newline="") as stream:
        stream.write("\n".join(headers) + "\n")
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        for card in cards:
            tags = ["JLPT::N3", "Prototype::OceanAndEmber", "Review::AIReviewed"]
            if card["priority"]:
                tags.append("Priority::" + card["priority"])
            writer.writerow([card["anki_guid"], *(escape(card[field]) for field in TSV_FIELDS), " ".join(tags)])
