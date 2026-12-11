"""Trace admission, unresolved evidence and review queues without moving lexical identities."""

from collections import Counter, defaultdict

from scripts.n3_beta_enrichment import enrich
from scripts.n3_inputs import pair_key
from scripts.vocabulary_rows import fold_reading


FOLLOW_LEVELS = ("N4", "N5", "N2")


def licensed_other_levels(evidence: list[dict]) -> list[str]:
    return [level for level in FOLLOW_LEVELS if any(ref["level"] == level for ref in evidence)]


def decision_for(sense: dict, cards: dict, holds: dict) -> dict:
    identifier = sense["sense_id"]
    if identifier in cards:
        return enrich(cards[identifier], sense)
    if identifier in holds:
        return {"status": "held_editorial", **holds[identifier]}
    if sense["n3_evidence_status"] != "licensed_source":
        return {"status": "held_n3_level",
                "reason": "No admitted N3 source evidence for this recovered sense",
                "licensed_other_level_review": licensed_other_levels(
                    [ref for proof in sense.get("recovery", []) for ref in proof["level_refs"]])}
    if not sense["dictionary"]:
        return {"status": "held_lexical_identity", "reason": "Source-only sense needs orthographic and semantic adjudication"}
    if not any(claim["disposition"] == "dictionary_sense_attached" for claim in sense["source_claims"]):
        return {"status": "held_partial_claims", "reason": "Only provisional source-to-dictionary relationships"}
    return {"status": "queued_bilingual", "reason": "Needs sense-specific EN/VI, examples and a separate semantic pass"}


def sort_card(item):
    return ({"P3": 0, "P4": 1, None: 2}[item["priority"]],
            item["frequency"]["rank"] if item["frequency"] else float("inf"), item["sense_id"])


def make_sense_queue(entries: list[dict], collisions: dict, conflict_ids: set) -> list[dict]:
    by_sense = defaultdict(set)
    for kind in ("ambiguous_expressions", "ambiguous_readings", "ambiguous_expression_reading_pairs", "cross_mode_faces"):
        for group in collisions[kind]:
            for identifier in group["sense_ids"]:
                by_sense[identifier].update(group["sense_ids"])
    items = []
    for entry in entries:
        for sense in entry["senses"]:
            identifier = sense["sense_id"]
            enrichment = sense["enrichment"]
            items.append({
                "sense_id": identifier, "entry_id": sense["entry_id"], "anki_guid": sense["anki_guid"],
                "status": enrichment["status"], "reason": enrichment.get("reason"),
                "batch": enrichment.get("batch"),
                "reviewer_type": enrichment.get("reviewer_type", enrichment.get("review", {}).get("reviewer_type")),
                "priority": sense["priority"], "frequency": sense["frequency"],
                "forms": sense["forms"], "has_level_conflict": identifier in conflict_ids,
                "related_collision_sense_ids": sorted(by_sense[identifier] - {identifier}),
                "source_row_ids": [claim["row_id"] for claim in sense["source_claims"]],
                "licensed_other_level_review": enrichment.get("licensed_other_level_review", []),
                "missing_beta_fields": [] if enrichment["status"] in {"eligible_beta", "resolved_to_existing"}
                                       else ["reviewed_en_vi", "reviewed_example_ja_en_vi"],
                **({"associated_sense_id": enrichment["association"]["target"]["sense_id"],
                    "associated_target_exported": enrichment["association"]["target_exported_at_review"]}
                   if enrichment["status"] == "resolved_to_existing" else {}),
            })
    return sorted(items, key=lambda item: (
        0 if item["batch"] == "phase3-approved" else 1 if item["status"] == "eligible_beta"
        else 2 if item["status"] == "queued_bilingual" else 3, *sort_card(item)))


def source_dispositions(baseline: dict, by_sense: dict) -> tuple[list, list]:
    rows, issues = [], []
    original = {row["row_id"]: row for row in baseline["source_rows"]}
    for item in by_sense.values():
        enrichment = item["enrichment"]
        for claim in item["source_claims"]:
            audit = original[claim["row_id"]]
            proof = enrichment.get("proof", {})
            approved_proof = proof.get("source_row_id") == claim["row_id"]
            supplemental = proof.get("partial_claim_review", {}) if approved_proof else {}
            binding = proof.get("lexical_binding", {}) if approved_proof else {}
            association = enrichment.get("association", {})
            same_as_existing = association.get("binding", {}).get("row_id") == claim["row_id"]
            resolved = {(part["field"], part["part"]) for part in supplemental.get("equivalences", [])}
            if same_as_existing:
                status = "represented_by_existing_identity"
            elif binding:
                status = "beta_support_reviewed_binding"
            elif supplemental:
                status = "beta_support_reviewed_claim"
            elif claim["disposition"] != "dictionary_sense_attached":
                status = "prototype_specific_sense_only" if approved_proof else "gloss_adjudication_pending"
            else:
                status = "beta_support" if approved_proof else "matched_claim_preserved"
            rows.append({**audit, "phase4_status": status, "sense_gate": enrichment["status"],
                         "proof_for_exported_form": approved_proof})
            for field in claim["gloss_claims"]:
                for position, part in enumerate(field["parts"], 1):
                    if (part["status"] != "matched" and (field["position"], position) not in resolved
                            and not (binding or same_as_existing)):
                        issues.append({"row_id": claim["row_id"], "sense_id": item["sense_id"],
                                       "field_position": field["position"], "fragment_position": position,
                                       "source_original": field["original"], **part,
                                       "phase4_status": ("conflict_retained" if part["status"] == "conflicting"
                                                         else "semantic_review_pending")})
    if len(rows) != len(original):
        raise ValueError("A licensed N3 source row lost its Phase 4 disposition")
    return sorted(rows, key=lambda row: row["row_id"]), sorted(issues, key=lambda row: (
        row["row_id"], row["field_position"], row["fragment_position"]))


def compare_level_fronts(cards: list[dict], baseline: dict) -> list[dict]:
    written, readings, n1 = defaultdict(list), defaultdict(list), defaultdict(list)
    for level in FOLLOW_LEVELS:
        for row in baseline["phase2"]["staging"][level]:
            form, reading = pair_key(row)
            reference = {"row_id": row["row_id"], "source_id": row["provenance"]["source_id"], "level": level}
            written[form].append((reading, reference))
            readings[reading].append((form, reference))
    for group in baseline["phase2"]["conflicts"]:
        if group["method"] == "same_expression_and_reading" and group["key"]:
            n1[tuple(group["key"])].extend(
                {"row_id": row["row_id"], "source_id": row["source_id"], "level": "N1"}
                for row in group["row_refs"] if row["level"] == "N1")
    results = []
    for card in cards:
        form, reading = card["Expression"], fold_reading(card["Reading"])
        same_pair = [ref for kana, ref in written[form] if kana == reading]
        same_pair.extend(n1[(form, reading)])
        reference_order = lambda row: row["row_id"]
        results.append({"sense_id": card["sense_id"], "same_pair_estimates": sorted(same_pair, key=reference_order),
                        "same_written_different_reading": sorted(
                            [ref for kana, ref in written[form] if kana != reading], key=reference_order),
                        "same_reading_different_written": sorted(
                            [ref for spelling, ref in readings[reading] if spelling != form], key=reference_order)})
    return results


def recovery_dispositions(records: list[dict]) -> list[dict]:
    return [{**case, "phase4_status": "held_n3_evidence",
             "licensed_other_level_review": licensed_other_levels(case["approved_level_refs"]),
             "reason_phase4": ("Reconciled against licensed Phase 2 row references at other levels" if
                               case["disposition"] == "licensed_elsewhere" else
                               "Pinned evidence supports review only and confers no N3 admission")}
            for case in records]


def summarize(approved: list, sense_queue: list, rows: list, cross_level: list) -> dict:
    states = dict(Counter(row["status"] for row in sense_queue))
    states.setdefault("queued_bilingual", 0)
    return {"scope": "N3", "work_state": "partial" if states.get("queued_bilingual") else "review",
            "sense_dispositions": states,
            "source_row_dispositions": dict(Counter(row["phase4_status"] for row in rows)),
            "beta_entries": len({note["entry_id"] for note in approved}),
            "beta_senses": len(approved), "beta_notes": len(approved), "beta_default_cards": len(approved),
            "beta_by_priority": dict(Counter(note["priority"] or "unknown" for note in approved)),
            "beta_with_other_level_candidates": sum(any(result[key] for key in (
                "same_pair_estimates", "same_written_different_reading", "same_reading_different_written"))
                for result in cross_level),
            "beta_original_examples": len(approved), "beta_imported_examples": 0,
            "human_qa": "pending_phase6", "human_reviewed_senses": 0, "release_ready": False}
