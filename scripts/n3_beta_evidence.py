"""Compare licensed claims with spelling-, reading- and POS-compatible dictionary senses."""

from collections import Counter, defaultdict
import re

from scripts.n3_inputs import pair_key
from scripts.n3_prototype import review_digest
from scripts.n3_semantics import gloss_parts, strict_gloss
from scripts.vocabulary_rows import fold_reading


LEVELS = ("N3", "N4", "N5", "N2")
PARTS = {
    "n": "noun", "n-suf": "suffix", "n-pref": "prefix", "pn": "pronoun", "adv": "adverb",
    "adv-to": "adverb", "adj-i": "i-adjective", "adj-na": "na-adjective", "adj-no": "no-modifier",
    "adj-pn": "adnominal", "int": "interjection", "exp": "expression", "conj": "conjunction",
    "prt": "particle", "vs": "suru-verb", "vs-s": "suru-verb", "vs-i": "suru-verb",
    "vs-c": "suru-verb", "no-adjective": "no-modifier", "suru verb": "suru-verb",
    "adverb taking the 'to' particle": "adverb", "pre-noun adjectival": "adnominal",
}
DESCRIPTIONS = (
    ("used as a suffix", "suffix"), ("used as a prefix", "prefix"), ("noun (common)", "noun"),
    ("pronoun", "pronoun"), ("adverb (", "adverb"), ("adjective (keiyoushi)", "i-adjective"),
    ("quasi-adjectives", "na-adjective"), ("genitive case particle 'no'", "no-modifier"),
    ("pre-noun adjectival", "adnominal"), ("interjection", "interjection"), ("expressions (", "expression"),
    ("conjunction", "conjunction"), ("verb suru", "suru-verb"), ("suru verb", "suru-verb"),
    ("ichidan verb", "verb"), ("godan verb", "verb"), ("kuru verb", "verb"),
)
GROUPS = {
    "editorial_evidence_needed": "editorial",
    "fragment_alignment_requires_review": "partial_claim",
    "fragment_conflict_requires_review": "partial_claim",
    "requires_independent_sense_alignment": "single_candidate",
    "requires_linkage_review_of_existing_identity": "existing_identity",
    "competing_dictionary_senses": "competing_candidates",
    "source_dictionary_conflict": "competing_candidates",
    "no_compatible_dictionary_form": "missing_form",
    "exact_form_licensed_at_other_level_only": "n3_level",
    "exact_form_n3_row_requires_same_sense_support": "n3_level",
    "no_exact_form_in_licensed_level_lists": "n3_level",
}
GROUP_ORDER = tuple(dict.fromkeys(GROUPS.values()))


def pointer(record: dict) -> tuple:
    return record["entry_id"], record["ordinal"]


def pos_roles(positions) -> set:
    roles = set()
    for pos in positions or ():
        value = pos.casefold()
        if re.fullmatch(r"v(?:1|2|4|5)\w*|vk|vz", value):
            roles.add("verb")
        roles.update(role for marker, role in DESCRIPTIONS if marker in value)
        if value in PARTS:
            roles.add(PARTS[value])
        elif value in {"noun", "verb", "adverb", "adnominal", "i-adjective", "na-adjective", "interjection",
                       "conjunction", "expression", "suffix", "prefix", "counter", "particle"}:
            roles.add(value)
    return roles


def compare_claim(row: dict, matches: list) -> dict:
    """Keep every qualifier and require complete evidence in a single compatible sense."""
    source_roles = pos_roles(row["pos"])
    hint = row["jmdict"] or {}
    fragments = [(i, j, part) for i, field in enumerate(row["en_glosses"], 1)
                 for j, part in enumerate(gloss_parts(field), 1)]
    options = []
    for match in matches:
        roles = pos_roles(match["pos"])
        if "suru-verb" in roles:
            roles.add("verb")
        pos_matches = bool(source_roles and source_roles <= roles)
        advisory = hint.get("entry_id") in {None, match["entry_id"]} and hint.get("sense_index") in {None, match["ordinal"]}
        exact = {strict_gloss(part) for gloss in match["glosses"] for part in gloss_parts(gloss)}
        exact_parts = [[i, j] for i, j, part in fragments if strict_gloss(part) in exact]
        options.append({"jmdict": list(pointer(match)), "pos_compatible": pos_matches, "source_pointer_agrees": advisory,
                        "exact_fragment_positions": exact_parts,
                        "open_fragment_positions": [[i, j] for i, j, _ in fragments if [i, j] not in exact_parts]})
    complete = [item["jmdict"] for item in options
                if fragments and item["pos_compatible"] and not item["open_fragment_positions"]]
    verified = complete[0] if len(complete) == 1 and any(
        item["jmdict"] == complete[0] and item["source_pointer_agrees"] for item in options) else None
    return {"row_id": row["row_id"], "source_id": row["provenance"]["source_id"], "level": row["level"],
            "pair": list(pair_key(row)), "source_pos": sorted(source_roles),
            "fragment_count": len(fragments), "options": options, "single_verified_sense": verified}


def verify_binding(sense: dict, row: dict, binding: dict, dictionary: dict, target: dict | None = None) -> dict:
    """Bind the original licensed row and full reviewed gloss to a specific pinned candidate."""
    proof = next((item for item in sense["source_claims"] if item["row_id"] == binding["row_id"]), None)
    if (sense["dictionary"] or sense["n3_evidence_status"] != "licensed_source" or row["level"] != "N3"
            or not proof or proof["disposition"] != "source_sense_pending" or row["row_id"] != proof["row_id"]
            or sense["sense_id"] != binding["sense_id"] or review_digest(proof) != binding["claim_sha256"]):
        raise ValueError("Lexical binding requires the original pinned N3 source-only sense")
    pair = pair_key(row)
    if variant := binding.get("variant"):
        alternative = tuple(variant["target_pair"])
        source = variant["reference"]
        verified_forms = {(form["expression"], form["reading_key"]) for form in target["forms"]
                          if form["n3_evidence_status"] == "licensed_source"} if target else set()
        if (not target or binding.get("target_sense_id") != target["sense_id"] or alternative not in verified_forms
                or pair == alternative or fold_reading(pair[0]) != pair[1] or alternative[1] != pair[1]
                or source["use"] not in {"reference_only", "CC-BY-SA-4.0"} or not source["url"].startswith("https://")
                or not source["publisher"].strip() or not source["locator"].strip()):
            raise ValueError("A kana variant association requires the same reading, licensed target and independent reference")
        pair = alternative
    candidates = dictionary.get(pair, [])
    options = compare_claim(row, candidates)["options"]
    chosen = next((match for match in candidates if list(pointer(match)) == binding["jmdict"]), None)
    option = next((item for item in options if item["jmdict"] == binding["jmdict"]), None)
    if not chosen or not option["pos_compatible"] or not option["source_pointer_agrees"] or not binding["reason"].strip():
        raise ValueError("Lexical binding must match spelling, reading, POS and the source dictionary locator")
    disagreements = [item for item in options if item["jmdict"] != binding["jmdict"]]
    if any(item["pos_compatible"] and not item["open_fragment_positions"] for item in disagreements):
        raise ValueError("Another compatible dictionary sense fully supports this source row")
    required = {(field["position"], position): part["status"] for field in proof["gloss_claims"]
                for position, part in enumerate(field["parts"], 1)}
    mapped = {(part["field"], part["part"]) for part in binding["equivalences"]}
    if (not required or "conflicting" in required.values() or mapped != required.keys()
            or len(mapped) != len(binding["equivalences"])
            or any(part["dictionary_gloss"] not in chosen["glosses"] or not part["reason"].strip()
                   for part in binding["equivalences"])):
        raise ValueError("A lexical binding requires an individually reviewed equivalence for every fragment")
    return chosen


def remaining_evidence(group: str, rows: list[dict], candidates: list[dict]) -> tuple:
    if group == "editorial":
        return ("An editorial construction or usage question is still open.",
                "Verify the specific construction, reading, register or valency in the prior editorial assessment.")
    if group == "n3_level" and not rows:
        return ("All exact forms lack an admitted level row in the pinned sources.",
                "Add licensed evidence for the exact form, reading and meaning at N3. Other-level estimates may be tracked separately.")
    if group == "n3_level":
        if any(row["single_verified_sense"] for row in rows):
            return ("An exact licensed form has sense evidence for a different dictionary pointer.",
                    "Require an independently licensed row about this specific sense before proposing a level handoff.")
        return ("Exact level-list rows exist, but no row uniquely corroborates this dictionary sense.",
                "Resolve the recorded POS, full gloss or source-pointer differences for a specific level row.")
    if group == "missing_form" and candidates:
        return ("Admitted candidate variants are visible, but the original spelling and reading have no compatible exact dictionary form.",
                "Verify the original form as a variant in this meaning or document a supported correction without replacing the original.")
    if group == "missing_form":
        return ("The exact source form and reading have no compatible dictionary sense or admitted variant reference.",
                "Verify the source transcription, lemma or affix boundary in an independent reference.")
    if any(row["single_verified_sense"] for row in rows):
        return ("A complete qualified row can be checked directly, but the independent lexical or learner-facing review is still open.",
                "Review the candidate, competing meanings, existing identities and learner-facing example before admission.")
    blockers = set()
    for row in rows:
        for option in row["options"]:
            if option["open_fragment_positions"]:
                blockers.add("unmatched qualified glosses")
            if not option["pos_compatible"]:
                blockers.add("part of speech")
            if not option["source_pointer_agrees"]:
                blockers.add("source dictionary locator")
    detail = ", ".join(sorted(blockers)) if blockers else "source sense ambiguity"
    return (f"The available rows leave evidence open for {detail}.",
            "Resolve the cited row and fragment positions for one sense. Preserve conflicting glosses or distinct senses separately.")


def adjudication_records(baseline: dict, predecessor: dict, assessments: dict) -> tuple[list, dict]:
    """Build current dispositions from explicit reviews and fully supported cross-level claims."""
    dictionary, _ = baseline["beta_dictionary"]
    senses = baseline["by_sense"]
    by_pair = defaultdict(list)
    by_row_id = {}
    for level in LEVELS:
        for row in baseline["phase2"]["staging"][level]:
            by_pair[pair_key(row)].append(row)
            by_row_id[row["row_id"]] = row
    records = []
    for identifier, previous in predecessor["held_audit"].items():
        group = GROUPS[previous["state"]]
        sense = senses[identifier]
        dictionary_sense = list(pointer(sense["dictionary"])) if sense["dictionary"] else None
        exact_pairs = {(form["expression"], form["reading_key"]) for form in sense["forms"]}
        all_exact_rows = {row["row_id"]: row for pair in exact_pairs for row in by_pair[pair]}
        source_rows = (all_exact_rows.values() if group in {"n3_level", "single_candidate", "existing_identity",
                                                           "competing_candidates", "missing_form"} else
                       [by_row_id[claim["row_id"]] for claim in sense["source_claims"]])
        evidence_rows = [compare_claim(row, dictionary.get(pair_key(row), []))
                         for row in sorted(source_rows, key=lambda item: item["row_id"])]
        variant_rows = {}
        for claim in sense["source_claims"]:
            if group != "missing_form":
                continue
            for form in claim["alternate_spellings"] or ():
                for row in by_pair[form, claim["pair"][1]]:
                    variant_rows[row["row_id"]] = row
        variant_evidence = [compare_claim(row, dictionary.get(pair_key(row), []))
                            for row in sorted(variant_rows.values(), key=lambda item: item["row_id"])]
        other_levels = [row for row in evidence_rows if group == "n3_level" and row["level"] in {"N4", "N5", "N2"}
                        and dictionary_sense and row["single_verified_sense"] == dictionary_sense]
        review = assessments.get(identifier)
        if review:
            method = "individual_ai_review"
            outcome, reason, reopen = (review[key] for key in ("outcome", "reason", "reopen_condition"))
        elif other_levels:
            method = "complete_qualified_source_match"
            outcome = "supported_other_level_candidate"
            reason = "All qualified fragments, POS and the source locator support this exact JMdict sense at another level."
            reopen = "Review this candidate in its licensed level after owner approval. N3 still requires independent evidence."
        else:
            method = "evidence_comparison_only"
            outcome = "still_held"
            reason, reopen = remaining_evidence(group, evidence_rows, variant_evidence)
        current = sense["enrichment"]["status"]
        if (outcome == "admitted") != (current == "eligible_beta"):
            raise ValueError(f"Current held adjudication does not reconcile for {identifier}")
        records.append({"sense_id": identifier, "entry_id": sense["entry_id"], "anki_guid": sense["anki_guid"],
                        "queue": group, "baseline_status": previous["current_status"], "current_status": current,
                        "outcome": outcome, "method": method, "reason": reason, "reopen_condition": reopen,
                        "forms": sense["forms"], "pinned_jmdict": dictionary_sense,
                        "licensed_claim_evidence": evidence_rows, "licensed_variant_evidence": variant_evidence,
                        "recovery_cases": previous["recovery_case_ids"],
                        "other_level_support": [{key: row[key] for key in ("row_id", "source_id", "level", "pair",
                                                                         "single_verified_sense")}
                                                for row in other_levels],
                        **({"assessment": review} if review else {})})
    counts = {group: Counter(row["outcome"] for row in records if row["queue"] == group) for group in GROUP_ORDER}
    return records, {"baseline_held": len(records), "by_queue": {k: dict(v) for k, v in counts.items()},
                     "by_outcome": dict(Counter(row["outcome"] for row in records)),
                     "by_method": dict(Counter(row["method"] for row in records))}


def evidence_checkpoints(records: list, predecessor: dict) -> dict:
    """Checksum the individual decisions and keep the derived level sweep independently resumable."""
    reviews = defaultdict(list)
    level = []
    for record in records:
        if "assessment" in record:
            reviews[record["assessment"]["batch"]].append(record)
        if record["queue"] == "n3_level":
            level.append(record)

    def checkpoint(items: list) -> dict:
        return {"processed": len(items), "first_sense_id": items[0]["sense_id"], "last_sense_id": items[-1]["sense_id"],
                "input_sha256": review_digest([predecessor["held_audit"][item["sense_id"]] for item in items]),
                "decisions_sha256": review_digest(items), "outcomes": dict(Counter(item["outcome"] for item in items))}

    return {"individual_review_batches": {batch: checkpoint(items) for batch, items in sorted(reviews.items())},
            "level_comparison_groups": [checkpoint(level[index:index + 150]) for index in range(0, len(level), 150)]}
