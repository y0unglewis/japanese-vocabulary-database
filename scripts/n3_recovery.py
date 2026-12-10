"""Account for the N3 comparison queue using only independently admitted lexical data."""

from collections import defaultdict

from scripts.n3_inputs import comparison_pair, detached_annotation, pair_key


# Explicit review proposals for compound spellings and affix-marked locators. The
# pinned dictionary must attest each proposed pair before it can be projected.
CORRECTED_PAIRS = {
    "4ff3fa54488bd6a98e67cbc2f7234f35": ([("在る", "ある"), ("有る", "ある")], "separate_variant_spellings"),
    "1775cde059fad7f365a9b680a8ddddcd": ([("～観", "〜かん")], "affix_marker_required"),
    "c90e95b4490f4f9448c59c7606f9ec98": ([("確か", "たしか")], "documented_kanji_form"),
    "2980959abaa0a2c6487a79eb14eb2e99": ([("～敗", "〜はい")], "affix_marker_required"),
}
UNSUPPORTED_LINKS = {
    "0c8f8b2a3a813c02405ec374b0a5a752": [("たった", "たった")],
}


def staged_index(staging: dict) -> dict:
    pairs = defaultdict(list)
    for rows in staging.values():
        for row in rows:
            pairs[pair_key(row)].append(row)
    return pairs


def recovery_targets(handoff: dict, comparison: dict) -> set:
    if not comparison:
        return set()
    targets = {comparison_pair(record, comparison) for record in handoff["queue"]}
    targets.update(pair for key in CORRECTED_PAIRS.values() for pair in key[0])
    targets.update(pair for values in UNSUPPORTED_LINKS.values() for pair in values)
    targets.update(detached_annotation(comparison[record["row_id"]]) for record in handoff["unresolved"])
    return targets - {None}


def pointers(matches: list[dict]) -> list[dict]:
    return [{"entry_id": item["entry_id"], "ordinal": item["ordinal"], "basis": item["form_basis"]}
            for item in matches]


def source_refs(rows: list[dict]) -> list[dict]:
    return [{"row_id": row["row_id"], "source_id": row["provenance"]["source_id"], "level": row["level"],
             "url": row["provenance"]["url"]} for row in rows]


def recover_pairs(handoff: dict, comparison: dict, dictionary: dict, dictionary_available: bool) -> tuple[list, list, list]:
    approved = staged_index(handoff["staging"])
    reports, recovered = [], []
    for target in handoff["queue"]:
        pair = comparison_pair(target, comparison)
        identifier = target["pair_id"]
        record = {"pair_id": identifier, "comparison_row_ids": [ref["row_id"] for ref in target["row_refs"]],
                  "phase2_pointer_count": len(target["jmdict_candidates"]), "disposition": "held",
                  "reason": "no_licensed_pair_proof", "verified_pairs": [], "approved_level_refs": [], "dictionary_senses": []}
        reports.append(record)
        if not pair:
            record["reason"] = "pinned_comparison_archive_missing"
            continue
        if identifier in UNSUPPORTED_LINKS:
            record["reason"] = "proposed_kana_lexeme_does_not_verify_original_spelling_and_reading"
            record["related_dictionary_senses"] = [ref for related in UNSUPPORTED_LINKS[identifier]
                                                    for ref in pointers(dictionary.get(related, []))]
            continue
        proposals, reason = CORRECTED_PAIRS.get(identifier, ([pair], "pinned_jmdict_pair_and_sense_restrictions"))
        for proposal in proposals:
            matches = dictionary.get(proposal, [])
            other_levels = approved.get(proposal, [])
            ids = {match["entry_id"] for match in matches}
            if matches:
                record["dictionary_senses"].extend(pointers(matches))
            if other_levels:
                record["approved_level_refs"].extend(source_refs(other_levels))
            if len(ids) == 1:
                record["verified_pairs"].append(list(proposal))
                record.update(disposition="recovered_lexical_evidence", reason=reason)
                recovered.append({"key": proposal, "matches": matches, "case_id": identifier, "level_rows": other_levels,
                                  "comparison_row_ids": record["comparison_row_ids"]})
            elif other_levels:
                record["verified_pairs"].append(list(proposal))
                record.update(disposition="licensed_elsewhere", reason="approved_source_attests_pair_at_another_level")
                recovered.append({"key": proposal, "matches": [], "case_id": identifier, "level_rows": other_levels,
                                  "comparison_row_ids": record["comparison_row_ids"]})
            elif ids and record["disposition"] == "held":
                record["reason"] = "multiple_compatible_lexical_entries_need_adjudication"
            elif not dictionary_available and record["disposition"] == "held":
                record["reason"] = "pinned_dictionary_missing"
    annotations = []
    for target in handoff["unresolved"]:
        locator = target["row_id"]
        record = {"row_id": locator, "disposition": "held", "reason": "annotation_requires_corroboration",
                  "verified_pair": None, "approved_level_refs": [], "dictionary_senses": []}
        annotations.append(record)
        if not comparison:
            record["reason"] = "pinned_comparison_archive_missing"
            continue
        key = detached_annotation(comparison[locator])
        if not key:
            continue
        licensed_rows = approved.get(key, [])
        interjections = [item for item in dictionary.get(key, []) if any("interjection" in part for part in item["pos"])]
        if not licensed_rows and not interjections:
            continue
        record["verified_pair"] = list(key)
        record["approved_level_refs"] = source_refs(licensed_rows)
        record["dictionary_senses"] = pointers(interjections)
        if any(row["level"] == "N3" for row in licensed_rows):
            record.update(disposition="already_represented", reason="duplicated_interjection_annotation_corroborated")
        elif len({item["entry_id"] for item in interjections}) == 1 or licensed_rows:
            record.update(disposition="recovered_lexical_evidence", reason="duplicated_interjection_annotation_corroborated")
            matches = interjections if len({item["entry_id"] for item in interjections}) == 1 else []
            recovered.append({"key": key, "matches": matches, "case_id": locator, "level_rows": licensed_rows,
                              "comparison_row_ids": [locator]})
        else:
            record["reason"] = "multiple_compatible_interjections_need_adjudication"
    return reports, annotations, recovered
