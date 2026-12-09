"""Build reviewable lexical entries, sense assignments and source reconciliation."""

from collections import Counter, defaultdict

from scripts.n3_dictionary import verb_metadata
from scripts.n3_frequency import apply_frequency
from scripts.n3_identity import Registry
from scripts.n3_inputs import pair_identifier, pair_key
from scripts.n3_recovery import source_refs
from scripts.n3_semantics import adjudicate_glosses, screen_example, select_sense


def compact_form(pair: tuple[str, str], display: str | None = None, *, evidence: str = "licensed_source") -> dict:
    form, reading = pair
    role = "suffix" if reading.startswith("〜") else "prefix" if reading.endswith("〜") else None
    return {"expression": form, "reading": display or reading, "reading_key": reading, "affix_role": role,
            "n3_evidence_status": evidence}


def lexical_category(forms: list[dict], parts: list[str]) -> str:
    if any(form["affix_role"] for form in forms) or any(part in {"pref", "suf", "prefix", "suffix", "counter"} for part in parts):
        return "affix_or_counter"
    if any(part in {"prt", "aux", "aux-v", "aux-adj"} or part.startswith(("particle", "auxiliary")) for part in parts):
        return "grammaticalized_vocabulary"
    if any(part == "exp" or "expression" in part for part in parts):
        return "set_expression"
    return "word"


def dictionary_anchor(match: dict, version: str) -> tuple[str, str]:
    entry_anchor = f"jmdict:{match['entry_id']}"
    return entry_anchor, f"{entry_anchor}:{version}:{match['ordinal']}"


def n3_level_evidence(keys: set[tuple[str, str]], level_rows: dict, historical: dict) -> list[dict]:
    refs = {r["row_id"]: r for key in sorted(keys) for r in level_rows.get(key, [])}
    ordered_rows = [refs[row_id] for row_id in sorted(refs)]
    levels = [{**item, "pair": list(pair_key(refs[item["row_id"]])), "method": "licensed_source_level_estimate"}
              for item in source_refs(ordered_rows)]
    for row in ordered_rows:
        if previous := (row["classification"] or {}).get("previous"):
            if previous.get("level"):
                levels.append({"row_id": row["row_id"], "source_id": previous.get("sourceId"),
                               "level": previous["level"], "pair": list(pair_key(row)),
                               "method": "historical_prior_classification"})
    for key in sorted(keys):
        levels.extend(sorted(historical.get(key, []), key=lambda item: item["row_id"]))
    return levels


def new_sense(registry: Registry, anchors: tuple[str, str], row_ids: list[str], forms: list[dict],
              match: dict | None, english: list[str], parts: list[str], evidence_status: str) -> dict:
    _, identity = registry.assign(*anchors, row_ids)
    group, transitivity = verb_metadata(parts)
    return {**identity, "forms": forms, "category": lexical_category(forms, parts),
            "en_glosses": english, "vi_glosses": None, "pos": parts, "verb_group": group, "transitivity": transitivity,
            "dictionary": match, "source_refs": [], "source_claims": [], "level_evidence": [], "example_candidates": [],
            "examples_held": 0, "n3_evidence_status": evidence_status, "exam_evidence": {"official_exam": None, "official_sample": None},
            "frequency": None, "priority": None, "review_status": "needs_linguistic_review"}


def distinct_forms(rows: list[dict]) -> list[dict]:
    displays = {}
    for row in rows:
        displays.setdefault(pair_key(row), row["reading"])
    return [compact_form(key, displays[key]) for key in sorted(displays)]


def collect_historical(handoff: dict, primary_keys: set) -> dict:
    result = defaultdict(list)
    for group in handoff["conflicts"]:
        if group["method"] == "same_expression_and_reading" and group["key"]:
            key = tuple(group["key"])
            if key in primary_keys:
                for row in group["row_refs"]:
                    if row["level"] == "N1" or row["source_id"] == "open-anki-jlpt":
                        result[key].append({"row_id": row["row_id"], "source_id": row["source_id"],
                                            "level": row["level"], "method": "phase2_cross_level_comparison"})
    return result


def licensed_groups(rows: list[dict], dictionary: dict, corrections: dict, version: str, registry: Registry) -> dict:
    groups = defaultdict(list)
    for row in sorted(rows, key=lambda item: item["source_record_id"]):
        correction = corrections.get(row["row_id"])
        match, reason = select_sense(row, dictionary.get(pair_key(row), []), correction)
        anchors = dictionary_anchor(match, version) if match else registry.source_anchors(row["source_record_id"])
        groups[registry.canonical_anchors(*anchors)].append((row, match, reason, correction))
    return groups


def make_licensed_senses(groups: dict, registry: Registry, dictionary: dict, level_rows: dict, historical: dict):
    senses, row_report, example_report = {}, [], []
    for anchors, members in sorted(groups.items()):
        rows = [item[0] for item in members]
        first_row, match, _, _ = members[0]
        english = list(match["glosses"] if match else first_row["en_glosses"])
        parts = list(match["pos"] if match else first_row["pos"] or [])
        sense = new_sense(registry, anchors, [row["source_record_id"] for row in rows], distinct_forms(rows),
                          match, english, parts, "licensed_source")
        senses[anchors[1]] = sense
        sense["source_refs"] = [{**row["provenance"], "row_id": row["row_id"],
                                "source_record_id": row["source_record_id"]} for row in rows]
        sense["level_evidence"] = n3_level_evidence({pair_key(row) for row in rows}, level_rows, historical)
        for row, matched, reason, correction in members:
            alternatives = dictionary.get(pair_key(row), [])
            gloss_claims, candidate_senses = adjudicate_glosses(row, alternatives, matched, correction)
            counts = Counter(part["status"] for gloss in gloss_claims for part in gloss["parts"])
            disposition = "source_sense_pending"
            if matched:
                disposition = ("dictionary_sense_provisional" if counts["conflicting"] or counts["unassigned"]
                               else "dictionary_sense_attached")
            claim = {"row_id": row["row_id"], "pair": list(pair_key(row)), "original_expression": row["expression"],
                     "original_reading": row["reading"], "source_glosses": row["en_glosses"], "source_pos": row["pos"],
                     "source_dictionary_claim": row["jmdict"], "alternate_spellings": row["other_forms"],
                     "alternate_readings": row["other_readings"], "classification": row["classification"], "reason": reason,
                     "gloss_claims": gloss_claims, "candidate_dictionary_senses": candidate_senses,
                     "disposition": disposition}
            if matched:
                claim["matched_form_basis"] = matched["form_basis"]
            if correction:
                claim["correction"] = correction["reason"]
                claim["held_source_glosses"] = correction.get("held_glosses", [])
            sense["source_claims"].append(claim)
            row_report.append({"row_id": row["row_id"], "entry_id": sense["entry_id"], "sense_id": sense["sense_id"],
                               "disposition": disposition, "gloss_parts": {status: counts[status] for status in
                                                                          ("matched", "conflicting", "unassigned")},
                               "reason": reason, "comparison_pair_id": pair_identifier(pair_key(row)),
                               "source_claims_combined": len(members)})
            for example in row["examples"] or []:
                status, explanation = screen_example(example, row, sense, alternatives)
                example_report.append({"row_id": row["row_id"], "source_example_position": example["source_position"],
                                       "sense_id": sense["sense_id"], "status": status, "reason": explanation,
                                       "ja_id": example["source"]["japanese"]["id"], "en_id": example["source"]["english"]["id"]})
                if status == "alignment_candidate":
                    sense["example_candidates"].append({**example, "sense_id": sense["sense_id"], "alignment": explanation,
                                                        "alignment_review": "heuristic_pending_review", "row_id": row["row_id"]})
                else:
                    sense["examples_held"] += 1
    return senses, row_report, example_report


def add_recovered_senses(senses: dict, recovered: list[dict], registry: Registry, version: str) -> None:
    for record in sorted(recovered, key=lambda item: (item["key"], item["case_id"])):
        form = compact_form(record["key"], evidence="needs_n3_evidence")
        level_rows = sorted(record["level_rows"], key=lambda item: item["source_record_id"])
        for match in record["matches"] or [None]:
            for fallback in ([None] if match else level_rows):
                if match:
                    anchors = dictionary_anchor(match, version)
                    english, parts = list(match["glosses"]), list(match["pos"])
                else:
                    anchors = registry.source_anchors(fallback["source_record_id"], recovery=True)
                    english, parts = fallback["en_glosses"], fallback["pos"] or []
                anchors = registry.canonical_anchors(*anchors)
                if anchors[1] not in senses:
                    senses[anchors[1]] = new_sense(registry, anchors, [], [], match, english, parts, "needs_n3_evidence")
                sense = senses[anchors[1]]
                if not any(existing["expression"] == form["expression"] and existing["reading_key"] == form["reading_key"]
                           for existing in sense["forms"]):
                    sense["forms"].append(form)
                proof = {"recovery_case_id": record["case_id"], "verified_form": form, "level_refs": source_refs(level_rows),
                         "n3_evidence_status": "needs_n3_evidence"}
                sense.setdefault("recovery", []).append(proof)
                levels = [{**ref, "pair": list(record["key"]), "method": "licensed_source_level_estimate"}
                          for ref in proof["level_refs"]]
                levels.extend({"row_id": locator, "source_id": "open-anki-jlpt", "level": "N3",
                               "pair": list(record["key"]), "method": "comparison_only_level_unverified"}
                              for locator in record["comparison_row_ids"])
                for level in levels:
                    if level not in sense["level_evidence"]:
                        sense["level_evidence"].append(level)


def structure_entries(senses: list[dict]) -> list[dict]:
    by_entry = defaultdict(list)
    homophones = defaultdict(set)
    homographs = defaultdict(set)
    for sense in senses:
        by_entry[sense["entry_id"]].append(sense)
        for form in sense["forms"]:
            homophones[form["reading_key"]].add((sense["entry_id"], form["expression"]))
            homographs[form["expression"]].add((sense["entry_id"], form["reading_key"]))
    output = []
    for entry_id, children in sorted(by_entry.items()):
        forms = {(form["expression"], form["reading_key"]) for sense in children for form in sense["forms"]}
        output.append({"entry_id": entry_id, "scope": "N3", "senses": sorted(children, key=lambda sense: sense["sense_id"]),
                       "relations": {"multiple_senses": len(children) > 1,
                                     "possible_homograph": any(len(homographs[form]) > 1 for form, _ in forms),
                                     "possible_homophone": any(len({entry for entry, _ in homophones[reading]}) > 1
                                                               for _, reading in forms),
                                     "written_form_reading_pairs": len(forms)}})
    return output


def build_canonical(handoff: dict, dictionary: dict, recovered: list[dict], corrections: dict,
                    version: str, corpus: dict, previous_registry: dict | None) -> tuple:
    registry = Registry(previous_registry)
    rows = handoff["staging"]["N3"]
    all_levels = defaultdict(list)
    for staged_rows in handoff["staging"].values():
        for row in staged_rows:
            all_levels[pair_key(row)].append(row)
    primary_pairs = {pair_key(row) for row in rows}
    groups = licensed_groups(rows, dictionary, corrections, version, registry)
    senses, row_report, example_report = make_licensed_senses(
        groups, registry, dictionary, all_levels, collect_historical(handoff, primary_pairs)
    )
    add_recovered_senses(senses, recovered, registry, version)
    children = list(senses.values())
    apply_frequency(children, corpus)
    registry.validate()
    if len(row_report) != len(rows) or len({row["row_id"] for row in row_report}) != len(rows):
        raise ValueError("Every licensed N3 staging row needs exactly one canonical disposition")
    if len(example_report) != handoff["counts"]["rights_verified_examples"]:
        raise ValueError("Every rights-verified Phase 2 example needs a semantic screening disposition")
    conflicts = [{"sense_id": sense["sense_id"], "entry_id": sense["entry_id"], "forms": sense["forms"],
                  "evidence": sense["level_evidence"], "disposition": "review_level_conflict"}
                 for sense in children if len({item["level"] for item in sense["level_evidence"]}) > 1]
    return structure_entries(children), registry.data, row_report, example_report, conflicts
