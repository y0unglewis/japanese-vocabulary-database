"""Re-screen held N3 decisions against the same licensed rows and pinned dictionary."""

from collections import Counter, defaultdict
from pathlib import Path
from shutil import copyfileobj
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from scripts.n3_beta_enrichment import read_tsv
from scripts.n3_beta_reports import decision_for, sort_card
from scripts.n3_dictionary import audit_dictionary
from scripts.n3_inputs import pair_key


EDITORIAL_FIELDS = ("sense_id", "dictionary", "assessment", "next_evidence")


def dictionary_key(record: dict) -> tuple:
    return record["entry_id"], record["ordinal"]


def form_keys(sense: dict) -> set[tuple[str, str]]:
    return {(form["expression"], form["reading_key"]) for form in sense["forms"]}


def lexical_state(candidates: list, related: list, claims: list) -> str:
    if not candidates:
        return "no_compatible_dictionary_form"
    if any(part["status"] == "conflicting" for claim in claims for field in claim["gloss_claims"]
           for part in field["parts"]):
        return "source_dictionary_conflict"
    if len(candidates) > 1:
        return "competing_dictionary_senses"
    if related:
        return "requires_linkage_review_of_existing_identity"
    return "requires_independent_sense_alignment"


def level_state(refs: list) -> str:
    if any(ref["level"] == "N3" for ref in refs):
        return "exact_form_n3_row_requires_same_sense_support"
    if refs:
        return "exact_form_licensed_at_other_level_only"
    return "no_exact_form_in_licensed_level_lists"


def pinned_dictionary(baseline: dict, keys: set) -> tuple[dict, int]:
    with TemporaryDirectory() as directory, ZipFile(baseline["phase3_archive"]) as archive:
        path = Path(directory) / "JMdict_e.gz"
        with archive.open("replay/JMdict_e.gz") as source, path.open("wb") as output:
            copyfileobj(source, output)
        return audit_dictionary(path, keys)


def build_held_audit(baseline: dict, curation: Path, holds: dict, hold_history: dict) -> tuple[list, dict]:
    senses = baseline["by_sense"]
    prototype_ids = {note["sense_id"] for note in baseline["prototype"]}
    historical_holds = {identifier: {"batch": batch, "reason": reason}
                        for batch, items in hold_history.items() for identifier, reason in items.items()}
    screened = [(sense, decision_for(sense, {}, historical_holds)) for sense in sorted(senses.values(), key=sort_card)
                if sense["sense_id"] not in prototype_ids]
    screened = [(sense, prior) for sense, prior in screened if prior["status"].startswith("held_")]
    assessed = {row["sense_id"]: row for row in read_tsv(curation / "editorial-assessments.tsv", EDITORIAL_FIELDS)}
    if set(assessed) != set(historical_holds) or set(holds) - set(assessed):
        raise ValueError("Each historical editorial hold must have an explicit evidence assessment")
    if any(not row["assessment"].strip() or not row["next_evidence"].strip() for row in assessed.values()):
        raise ValueError("Editorial assessment and next evidence required")
    keys = {key for sense, _ in screened for key in form_keys(sense)}
    dictionary, scanned = baseline["beta_dictionary"]

    licensed = defaultdict(list)
    for level, rows in baseline["phase2"]["staging"].items():
        for row in rows:
            key = pair_key(row)
            if key in keys:
                licensed[key].append({"row_id": row["row_id"], "level": level,
                                      "source_id": row["provenance"]["source_id"]})
    canonical = defaultdict(set)
    for sense in senses.values():
        if sense["dictionary"]:
            for key in form_keys(sense):
                canonical[key, dictionary_key(sense["dictionary"])].add(sense["sense_id"])

    records = []
    for sense, prior in screened:
        identifier = sense["sense_id"]
        original = prior["status"]
        current = sense["enrichment"]["status"]
        dictionary_id = dictionary_key(sense["dictionary"]) if sense["dictionary"] else None
        claims = sense["source_claims"]
        forms, related = [], set()
        for expression, reading in sorted(form_keys(sense)):
            key = expression, reading
            matches = []
            for match in dictionary.get(key, []):
                pointer = dictionary_key(match)
                neighbors = sorted(canonical[key, pointer] - {identifier})
                related.update(neighbors)
                matches.append({"jmdict": list(pointer), "form_basis": match["form_basis"],
                                "related_canonical_senses": neighbors})
            forms.append({"expression": expression, "reading_key": reading, "dictionary_matches": matches,
                          "licensed_level_rows": sorted(licensed[key], key=lambda ref: ref["row_id"])})
        refs = [ref for form in forms for ref in form["licensed_level_rows"]]
        pointers = {tuple(match["jmdict"]) for form in forms for match in form["dictionary_matches"]}
        record = {"sense_id": identifier, "priority": sense["priority"], "original_status": original,
                  "current_status": current, "forms": forms, "pinned_jmdict": dictionary_id,
                  "source_claims": [{"row_id": claim["row_id"], "disposition": claim["disposition"],
                                     "reason": claim["reason"],
                                     "candidate_dictionary_senses": claim["candidate_dictionary_senses"],
                                     "fragment_statuses": dict(Counter(part["status"] for field in claim["gloss_claims"]
                                                                     for part in field["parts"]))} for claim in claims],
                  "recovery_case_ids": sorted({case["recovery_case_id"] for case in sense.get("recovery", [])})}
        if original == "held_editorial":
            editorial = assessed[identifier]
            if editorial["dictionary"] != ":".join(map(str, dictionary_id or ())):
                raise ValueError(f"Editorial assessment uses a different JMdict sense: {identifier}")
            record.update({"state": "reviewed_admission" if current == "eligible_beta" else "editorial_evidence_needed",
                           "original_hold": historical_holds[identifier], "assessment": editorial["assessment"],
                           "next_evidence": editorial["next_evidence"]})
        elif original == "held_partial_claims":
            conflict = any(part["status"] == "conflicting" for claim in claims for field in claim["gloss_claims"]
                           for part in field["parts"])
            reviewed = sense["enrichment"].get("proof", {}).get("partial_claim_review")
            record["state"] = ("reviewed_admission" if reviewed else "fragment_conflict_requires_review"
                               if conflict else "fragment_alignment_requires_review")
            if reviewed:
                record["partial_claim_review"] = reviewed
        elif original == "held_lexical_identity":
            record["state"] = lexical_state(pointers, related, claims)
        else:
            record["state"] = level_state(refs)
        if current == "eligible_beta":
            record["admitted_in"] = sense["enrichment"]["batch"]
        records.append(record)
    summary = {"screened": len(records), "dictionary_entries_scanned": scanned,
               "by_original_status": dict(Counter(row["original_status"] for row in records)),
               "remaining": dict(Counter(row["current_status"] for row in records
                                         if row["current_status"].startswith("held_"))),
               "states": dict(Counter(row["state"] for row in records))}
    return records, summary
