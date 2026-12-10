"""Apply reviewed bilingual batches to pinned N3 senses without changing identity."""

import csv
from hashlib import sha256
from pathlib import Path
import re

from scripts.build_n3 import load_json
from scripts.n3_prototype import DISPLAY_POS, review_digest
from scripts.n3_semantics import observed_form
from scripts.vocabulary_rows import normalize_text


DRAFT_FIELDS = ("sense_id", "proof_row", "dictionary", "Expression", "Reading", "POS", "English", "Vietnamese",
                "ExampleJA", "ExampleEN", "ExampleVI", "Usage", "ContextCue")
REVIEW_FIELDS = ("sense_id", "content_sha256", "evidence_note")
HOLD_FIELDS = ("sense_id", "reason")
LICENSE = {"spdx": "CC-BY-SA-4.0", "url": "https://creativecommons.org/licenses/by-sa/4.0/"}
POS_EVIDENCE = {
    "noun": ("noun (common)",), "suru-verb": ("verb suru",), "adverb": ("adverb (fukushi)",),
    "na-adjective": ("keiyodoshi",), "i-adjective": ("adjective (keiyoushi)",),
    "conjunction": ("conjunction",), "pronoun": ("pronoun",), "interjection": ("interjection",),
    "adnominal": ("pre-noun adjectival",), "expression": ("expressions (phrases",),
    "particle": ("particle",), "counter": ("counter",), "prefix": ("prefix",),
    "prenominal": ("acting prenominally",), "no-modifier": ("genitive case particle 'no'",),
    "suffix": ("suffix",), "verb": ("ichidan verb", "godan verb", "kuru verb", "suru verb"),
}


def read_tsv(path: Path, fields: tuple) -> list:
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t", strict=True)
        if tuple(reader.fieldnames or ()) != fields:
            raise ValueError(f"Incorrect columns in {path.name}")
        rows = list(reader)
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        raise ValueError(f"Invalid UTF-8 TSV rows in {path.name}")
    if len({row["sense_id"] for row in rows}) != len(rows):
        raise ValueError(f"Duplicate stable sense ID in {path.name}")
    return rows


def verify_claim_review(proof: dict, dictionary: dict, review: dict) -> None:
    key = [dictionary["entry_id"], dictionary["ordinal"]]
    if (proof["disposition"] != "dictionary_sense_provisional" or proof["row_id"] != review["row_id"]
            or proof["candidate_dictionary_senses"] != [key] or review["claim_sha256"] != review_digest(proof)):
        raise ValueError("Reviewed claim must match the pinned provisional row and one exact dictionary sense")
    fragments = {(field["position"], index): part for field in proof["gloss_claims"]
                 for index, part in enumerate(field["parts"], 1)}
    unmatched = {position for position, part in fragments.items() if part["status"] == "unassigned"}
    equivalences = review["equivalences"]
    positions = {(part["field"], part["part"]) for part in equivalences}
    if (not unmatched or positions != unmatched or len(positions) != len(equivalences)
            or any(part["status"] == "conflicting" for part in fragments.values())
            or any(part["dictionary_gloss"] not in dictionary["glosses"] or not part["reason"].strip()
                   for part in equivalences)):
        raise ValueError("Reviewed claim must explain every unassigned fragment without conflicting evidence")


def compile_new_card(draft: dict, review: dict, sense: dict, stage: dict, batch: str,
                     claim_review: dict | None = None) -> dict:
    identifier = draft["sense_id"]
    proof = next((row for row in sense["source_claims"] if row["row_id"] == draft["proof_row"]), None)
    dictionary = sense["dictionary"]
    if (sense["n3_evidence_status"] != "licensed_source" or not dictionary or not proof
            or (claim_review is None and proof["disposition"] != "dictionary_sense_attached")):
        raise ValueError(f"Beta admission requires an independently supported N3 source claim: {identifier}")
    if claim_review is not None:
        if identifier != claim_review["sense_id"] or any(
                row["disposition"] == "dictionary_sense_attached" for row in sense["source_claims"]):
            raise ValueError("Reviewed claim must belong to a held sense without an attached claim")
        verify_claim_review(proof, dictionary, claim_review)
    expected_form = proof["original_expression"], proof["original_reading"]
    expected_dictionary = f"{dictionary['entry_id']}:{dictionary['ordinal']}"
    if (draft["Expression"], draft["Reading"]) != expected_form or draft["dictionary"] != expected_dictionary:
        raise ValueError(f"Beta bilingual content points to the wrong form or sense: {identifier}")
    if (review["content_sha256"] != review_digest(draft) or not review["evidence_note"].strip()
            or any(not draft[field].strip() for field in DRAFT_FIELDS if field not in {"Usage", "ContextCue"})):
        raise ValueError(f"Beta content requires a current semantic review: {identifier}")
    if draft["ExampleEN"] == draft["ExampleVI"] or not draft["ExampleJA"].endswith(("。", "？", "！", "」")):
        raise ValueError(f"Incomplete translated example: {identifier}")

    parts = [part.strip() for part in draft["POS"].split(",")]
    dictionary_pos = tuple(value.casefold() for value in dictionary["pos"])

    def has_evidence(part):
        if part == "particle":
            return "particle" in dictionary_pos
        return any(term in value for value in dictionary_pos for term in POS_EVIDENCE[part])

    if any(part not in DISPLAY_POS or not has_evidence(part) for part in parts):
        raise ValueError(f"Reviewed POS lacks support in {expected_dictionary}: {draft['Expression']} {draft['POS']}")
    verb = any(part in {"verb", "suru-verb"} for part in parts)
    group, valency = (sense["verb_group"], sense["transitivity"]) if verb else (None, None)
    if verb and (group is None or valency is None):
        raise ValueError(f"Reviewed verb metadata is incomplete: {identifier}")
    target = draft["Expression"].strip(" ～〜~")
    example = draft["ExampleJA"]
    adjective_inflection = ("i-adjective" in parts and target.endswith("い")
                            and re.search(re.escape(target[:-1]) + r"(?:かった|くない|くて|ければ|くなる)", example))
    if target not in example and not adjective_inflection and not observed_form(example, target, group):
        raise ValueError(f"Reviewed example has no headword or supported inflection: {draft['Expression']}")
    provenance = next(ref for ref in sense["source_refs"] if ref["row_id"] == draft["proof_row"])
    if stage[provenance["row_id"]]["level"] != "N3":
        raise ValueError(f"Reviewed source proof is outside N3: {identifier}")
    return {
        **{name: draft[name] for name in DRAFT_FIELDS[3:]},
        "entry_id": sense["entry_id"], "sense_id": identifier, "anki_guid": sense["anki_guid"],
        "priority": sense["priority"], "frequency": sense["frequency"],
        "SourceRow": draft["proof_row"], "provenance": provenance,
        "Source": (f"{provenance['source_id']} · {provenance['url']} · JMdict by EDRDG {expected_dictionary}"
                   " · CC BY-SA 4.0"),
        "VerbGroup": group or "", "Transitivity": valency or "",
        "KanaEligible": "yes" if normalize_text(draft["Expression"]) != normalize_text(draft["Reading"]) else "",
        "deck_tag": "Beta::OceanAndEmber", "batch": batch, "example_provenance": "original_ai_authored",
        **({"claim_review": claim_review} if claim_review else {}),
        "review": {"status": "ai_reviewed", "reviewer_type": "ai_semantic_second_pass",
                   "automated_checks": "passed", "human_reviewed": False, **review},
    }


def curate(directory: Path, baseline: dict) -> tuple[dict, dict, list, dict]:
    config = load_json(directory / "batches.json")
    if (config["version"] != baseline["pin"]["version"] or config["input_sha256"] != baseline["bundle"]["sha256"]):
        raise ValueError("The batch cursor does not match the pinned canonical input and version")
    finished = [item["id"] for item in config["batches"]]
    if len(finished) != len(set(finished)) or any(not batch.startswith("batch-") or not batch[6:].isdigit() for batch in finished):
        raise ValueError("Invalid or repeated batch names")
    accepted = {note["sense_id"]: {**note, "batch": "phase3-approved", "review": {
        "status": "ai_reviewed", "reviewer_type": "phase3_ai_review_adopted_verbatim",
        "automated_checks": "passed", "human_reviewed": False, **note["linguistic_review"]}}
        for note in baseline["prototype"]}
    held, reports, history = {}, [], {}
    stage = {row["row_id"]: row for row in baseline["phase2"]["staging"]["N3"]}
    reports.append({"batch": "phase3-approved", "processed": len(accepted), "eligible": len(accepted), "held": 0,
                    "reviewer_type": "phase3_ai_review_adopted_verbatim",
                    "version": config.get("prototype_introduced_in", config["version"]),
                    "input_sha256": config["input_sha256"]})
    for item in config["batches"]:
        batch = item["id"]
        scope = item.get("scope", "bilingual")
        if scope not in {"bilingual", "editorial_recheck", "partial_claim_recheck"}:
            raise ValueError(f"Unknown review scope in {batch}")
        content = directory / f"{batch}.tsv"
        review_path = directory / f"{batch}.review.tsv"
        hold_path = directory / f"{batch}.held.tsv"
        files = [content, review_path, hold_path]
        drafts = read_tsv(content, DRAFT_FIELDS)
        reviews = {row["sense_id"]: row for row in read_tsv(review_path, REVIEW_FIELDS)}
        rejected = {row["sense_id"]: row["reason"] for row in read_tsv(hold_path, HOLD_FIELDS)}
        if set(reviews) != {row["sense_id"] for row in drafts} or set(reviews) & set(rejected):
            raise ValueError(f"Batch lacks an independent review ledger or overlaps its holds: {batch}")
        processed = set(reviews) | set(rejected)
        editorial = scope == "editorial_recheck"
        if (processed & set(accepted) or (not editorial and processed & set(held))
                or (editorial and (not processed <= set(held) or rejected))
                or not processed <= set(baseline["by_sense"])
                or any(not reason.strip() for reason in rejected.values())):
            raise ValueError(f"Batch would overwrite a recorded decision or uses unknown IDs: {batch}")
        claim_reviews = {}
        if scope == "partial_claim_recheck":
            claims_path = directory / f"{batch}.claims.json"
            claims = load_json(claims_path)
            claim_reviews = {claim["sense_id"]: claim for claim in claims}
            if len(claim_reviews) != len(claims) or set(claim_reviews) != set(reviews) or rejected:
                raise ValueError(f"Expected one reviewed provisional claim for every admitted sense: {batch}")
            files.append(claims_path)
        for draft in drafts:
            identifier = draft["sense_id"]
            accepted[identifier] = compile_new_card(draft, reviews[identifier], baseline["by_sense"][identifier],
                                                    stage, batch, claim_reviews.get(identifier))
            if editorial:
                del held[identifier]
        held.update({identifier: {"batch": batch, "reason": reason, "reviewer_type": item["reviewer_type"]}
                     for identifier, reason in rejected.items()})
        history[batch] = rejected
        reports.append({"batch": batch, "processed": len(processed), "eligible": len(drafts), "held": len(rejected),
                        "reviewer_type": item["reviewer_type"], "version": item.get("introduced_in", config["version"]),
                        **({"scope": scope} if scope != "bilingual" else {}),
                        "input_sha256": config["input_sha256"], "sha256": {
                            path.name: sha256(path.read_bytes()).hexdigest() for path in files}})
    return accepted, held, reports, history


def enrich(card: dict, sense: dict) -> dict:
    return {
        "status": "eligible_beta", "batch": card["batch"],
        "display_form": {"expression": card["Expression"], "reading": card["Reading"]},
        "meanings": {"en": card["English"], "vi": card["Vietnamese"]},
        "pos": [part.strip() for part in card["POS"].split(",")], "verb_group": card["VerbGroup"] or None,
        "transitivity": card["Transitivity"] or None,
        "example": {"ja": card["ExampleJA"], "en": card["ExampleEN"], "vi": card["ExampleVI"],
                    "provenance": card["example_provenance"], "license": LICENSE},
        "usage": card["Usage"] or None, "context_cue": card["ContextCue"] or None,
        "proof": {"source_row_id": card["SourceRow"], "reference": card["provenance"],
                  "jmdict": {key: sense["dictionary"][key] for key in ("entry_id", "ordinal")},
                  **({"partial_claim_review": card["claim_review"]} if "claim_review" in card else {}),
                  "license": LICENSE},
        "review": card["review"],
    }
