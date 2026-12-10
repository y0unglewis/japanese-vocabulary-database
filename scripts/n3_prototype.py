"""Export the AI-reviewed Ocean & Ember N3 prototype as GUID-keyed Anki TSV."""

import csv
from hashlib import sha256
from html import escape
import json
from pathlib import Path

from scripts.n3_collisions import prototype_fronts
from scripts.vocabulary_rows import normalize_text


NOTE_TYPE = "Ocean & Ember N3 Prototype"
DECK = "JLPT N3 Ocean & Ember Prototype"
PROTOTYPE_SIZE = 50
LEGACY_FIELDS = ("Expression", "Reading", "English", "Vietnamese", "POS", "VerbGroup", "Transitivity",
                 "ExampleJA", "ExampleEN", "ExampleVI", "Usage", "Source", "KanaOptIn")
TSV_FIELDS = (*LEGACY_FIELDS[:-1], "ContextCue", "KanaEligible")
FIELDS = (*TSV_FIELDS, "KanaOptIn", "LegacyKanaKeep", "ListeningOptIn")
REQUIRED_SEED_FIELDS = {"SourceRow", *LEGACY_FIELDS[:-2], "ContextCue"}
DISPLAY_POS = {"verb": "động từ", "suru-verb": "động từ với する", "noun": "danh từ", "adverb": "trạng từ",
               "na-adjective": "tính từ đuôi な", "i-adjective": "tính từ đuôi い", "conjunction": "liên từ",
               "pronoun": "đại từ", "interjection": "thán từ", "adnominal": "từ bổ nghĩa danh từ",
               "expression": "cụm từ", "particle": "trợ từ", "counter": "từ đếm", "prefix": "tiền tố", "suffix": "hậu tố",
               "prenominal": "từ bổ nghĩa trước danh từ", "no-modifier": "danh từ bổ nghĩa với の"}
DISPLAY_GROUP = {"ichidan": "động từ nhóm II", "godan": "động từ nhóm I", "irregular": "động từ nhóm III"}
DISPLAY_TRANSITIVITY = {"transitive": "tha động từ", "intransitive": "tự động từ",
                        "both": "tha động từ / tự động từ"}


def review_digest(card: dict) -> str:
    return sha256(json.dumps(card, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def reviewed_metadata(card: dict, sense: dict, review: dict) -> dict:
    dictionary = sense["dictionary"]
    if (not dictionary or (str(dictionary["entry_id"]), str(dictionary["ordinal"])) != (review["Entry"], review["Sense"])
            or review_digest(card) != review["ContentSHA256"] or not review["ReviewNote"]):
        raise ValueError(f"Review no longer applies to {card['SourceRow']}")
    parts = {part.strip() for part in card["POS"].split(",")}
    raw = " ".join(dictionary["pos"]).casefold()
    permitted = {
        "noun": "noun (common)" in raw, "suru-verb": "verb suru" in raw,
        "verb": bool(sense["verb_group"]), "adverb": "adverb (" in raw,
        "na-adjective": "keiyodoshi" in raw, "conjunction": "conjunction" in raw,
    }
    if not parts <= {part for part, allowed in permitted.items() if allowed}:
        raise ValueError(f"Prototype part of speech lacks linked dictionary evidence for {card['SourceRow']}")
    transitivity = card["Transitivity"] or None
    restricted = bool(transitivity in {"transitive", "intransitive"} and sense["transitivity"] == "both")
    if (review["MetadataScope"] not in {"dictionary_sense", "example_construction"}
            or (card["VerbGroup"] or None) != sense["verb_group"]
            or (transitivity != sense["transitivity"] and not restricted)
            or restricted != (review["MetadataScope"] == "example_construction")):
        raise ValueError(f"Prototype verb metadata does not match its reviewed scope for {card['SourceRow']}")
    return {"dictionary_entry_id": dictionary["entry_id"], "dictionary_sense": dictionary["ordinal"],
            "canonical_transitivity": sense["transitivity"], "metadata_scope": review["MetadataScope"],
            "review_note": review["ReviewNote"], "content_sha256": review["ContentSHA256"]}


def make_prototype(seed: Path, review_path: Path, entries: list[dict], reconciliation: list[dict]) -> list[dict]:
    senses = {sense["sense_id"]: sense for entry in entries for sense in entry["senses"]}
    row_to_sense = {row["row_id"]: senses[row["sense_id"]] for row in reconciliation}
    with seed.open(encoding="utf-8", newline="") as stream:
        cards = list(csv.DictReader(stream, delimiter="\t", strict=True))
    with review_path.open(encoding="utf-8", newline="") as stream:
        reviews = list(csv.DictReader(stream, delimiter="\t", strict=True))
    review_by_source = {item["SourceRow"]: item for item in reviews}
    if len(reviews) != len(review_by_source) or set(review_by_source) != {item["SourceRow"] for item in cards}:
        raise ValueError("Every prototype note requires one content review")
    pairs, guids = set(), set()
    output = []
    for card in cards:
        if set(card) != REQUIRED_SEED_FIELDS or any(value is None for value in card.values()):
            raise ValueError("Prototype seed columns differ from the documented note model")
        if any(not card[field].strip() for field in REQUIRED_SEED_FIELDS - {"VerbGroup", "Transitivity", "ContextCue"}):
            raise ValueError("Prototype vocabulary, meaning and example fields must be present")
        verb = bool({part.strip() for part in card["POS"].split(",")} & {"verb", "suru-verb"})
        missing_verb_metadata = verb and (not card["VerbGroup"] or not card["Transitivity"])
        if (card["VerbGroup"] not in {"", "ichidan", "godan", "irregular"}
                or card["Transitivity"] not in {"", "transitive", "intransitive", "both"}
                or missing_verb_metadata):
            raise ValueError(f"Prototype verb metadata missing or invalid: {card['SourceRow']}")
        sense = row_to_sense[card["SourceRow"]]
        review_record = reviewed_metadata(card, sense, review_by_source[card["SourceRow"]])
        claim = next(item for item in sense["source_claims"] if item["row_id"] == card["SourceRow"])
        pair = card["Expression"], card["Reading"]
        if pair != (claim["original_expression"], claim["original_reading"]) or pair in pairs or sense["anki_guid"] in guids:
            raise ValueError(f"Prototype form, reading or note identity does not reconcile: {pair}")
        pairs.add(pair)
        guids.add(sense["anki_guid"])
        provenance = next(ref for ref in sense["source_refs"] if ref["row_id"] == card["SourceRow"])
        kana_eligible = normalize_text(card["Expression"]) != normalize_text(card["Reading"])
        attribution = (f"{provenance['source_id']} · {provenance['url']} · JMdict by EDRDG "
                       f"{review_record['dictionary_entry_id']}:{review_record['dictionary_sense']} · CC BY-SA 4.0")
        output.append({**card, "Source": attribution, "KanaOptIn": "",
                       "KanaEligible": "yes" if kana_eligible else "", "LegacyKanaKeep": "", "ListeningOptIn": "",
                       "entry_id": sense["entry_id"], "sense_id": sense["sense_id"], "anki_guid": sense["anki_guid"],
                       "frequency": sense["frequency"], "priority": sense["priority"],
                       "provenance": provenance, "example_provenance": "original_ai_authored_for_this_prototype",
                       "review_status": "ai_reviewed", "human_reviewed": False, "linguistic_review": review_record})
    if len(output) != PROTOTYPE_SIZE:
        raise ValueError(f"Expected {PROTOTYPE_SIZE} prototype notes, found {len(output)}")
    prototype_fronts(output)
    return sorted(output, key=lambda item: (item["frequency"]["rank"] if item["frequency"] else float("inf"),
                                             item["anki_guid"]))


def export_tsv(path: Path, cards: list[dict]) -> None:
    # Local Kana, grandfathering and Listening preferences stay unmapped on update.
    names = ("GUID", *TSV_FIELDS, "Tags")
    headers = ["#separator:Tab", "#html:true", f"#notetype:{NOTE_TYPE}", f"#deck:{DECK}",
               "#guid column:1", f"#tags column:{len(names)}", "#columns:" + "\t".join(names)]
    with path.open("w", encoding="utf-8", newline="") as stream:
        stream.write("\n".join(headers) + "\n")
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        for card in cards:
            tags = ["JLPT::N3", card.get("deck_tag", "Prototype::OceanAndEmber"), "Review::AIReviewed"]
            if card["priority"]:
                tags.append("Priority::" + card["priority"])
            display = {**card, "POS": ", ".join(DISPLAY_POS[part.strip()] for part in card["POS"].split(",") if part.strip()),
                       "VerbGroup": DISPLAY_GROUP.get(card["VerbGroup"], ""),
                       "Transitivity": DISPLAY_TRANSITIVITY.get(card["Transitivity"], "")}
            writer.writerow([card["anki_guid"], *(escape(display[field]) for field in TSV_FIELDS), " ".join(tags)])
