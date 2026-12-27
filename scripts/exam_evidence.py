"""Attach approved occurrence metadata to source rows and derive study tiers."""

from collections import defaultdict


LEVEL_ORDER = {"N5": 0, "N4": 1, "N3": 2, "N2": 3, "N1": 4}
OFFICIAL_KINDS = {"official_sample", "official_exam"}
EVIDENCE_KINDS = OFFICIAL_KINDS | {"community_unverified", "corpus", "textbook", "other"}
MATCH_STATUSES = {"verified", "ambiguous", "unverified"}
OBSERVATION_FIELDS = {
    "target", "source_id", "kind", "level", "document_id", "publication_date", "token_count",
    "distinct_document_count", "match_status", "match_method", "scope", "supports_core", "occurrence",
}


def relevant_official(level: str, observations: list[dict]) -> list[dict]:
    return [
        item for item in observations
        if item["kind"] in OFFICIAL_KINDS and item["match_status"] == "verified"
        and item["level"] in LEVEL_ORDER and LEVEL_ORDER[item["level"]] <= LEVEL_ORDER[level]
    ]


def occurrence_state(item: dict) -> str:
    counts = item.get("token_count"), item.get("distinct_document_count")
    if 0 in counts:
        return "verified_zero"
    if item.get("occurrence") == "present" or any(value is not None and value > 0 for value in counts):
        return "verified_positive"
    return "unknown"


def official_attestations(level: str, observations: list[dict]) -> list[dict]:
    return [item for item in relevant_official(level, observations) if occurrence_state(item) == "verified_positive"]


def scoped_measurements(entries: list[tuple[dict, dict]], comparison_row_ids: set[str]) -> dict:
    measured_rows = set()
    positive_keys = set()
    token_counts, document_counts = {}, {}
    for row, item in entries:
        state = occurrence_state(item)
        if state != "unknown":
            measured_rows.add(row["row_id"])
        if state == "verified_positive":
            positive_keys.add(row["comparison_key"])
        for field, counts in (("token_count", token_counts), ("distinct_document_count", document_counts)):
            if item[field] is not None:
                counts.setdefault(row["row_id"], set()).add(item[field])
    complete = bool(comparison_row_ids) and measured_rows == comparison_row_ids
    status = "verified_positive" if positive_keys else "verified_zero" if complete else "unknown"
    return {"status": status, "all_comparable_rows_measured_in_scope": complete,
            "attested_pairs": len(positive_keys) if positive_keys or complete else None,
            "token_counts_by_row": {key: sorted(values) for key, values in sorted(token_counts.items())},
            "distinct_document_counts_by_row": {key: sorted(values) for key, values in sorted(document_counts.items())}}


def bucket_exam_metrics(rows: list[dict], level: str) -> tuple[int | None, dict]:
    """Report word evidence only in the source bucket and scope where it was observed."""
    comparison_rows = [row for row in rows if row["comparison_key"]]
    comparison_ids = {row["row_id"] for row in comparison_rows}
    by_kind = {kind: defaultdict(list) for kind in sorted(OFFICIAL_KINDS)}
    for row in comparison_rows:
        for item in relevant_official(level, row["exam_evidence"] or []):
            scope_key = (item["source_id"], item["level"], item["scope"], item["document_id"])
            by_kind[item["kind"]][scope_key].append((row, item))
    combined_positive = set()
    details = {}
    for kind, scopes in by_kind.items():
        positives, known_documents = set(), set()
        scope_reports = []
        for (source, evidence_level, scope, document), entries in scopes.items():
            scope_reports.append({"source_id": source, "evidence_level": evidence_level, "scope": scope,
                                  "document_id": document, **scoped_measurements(entries, comparison_ids)})
            scope_positive = {row["comparison_key"] for row, item in entries
                              if occurrence_state(item) == "verified_positive"}
            positives.update(scope_positive)
            if scope_positive and document:
                known_documents.add(document)
        zero = bool(scope_reports) and all(item["status"] == "verified_zero" for item in scope_reports)
        details[kind] = {
            "status": "verified_positive" if positives else "verified_zero" if zero else "unknown",
            "attested_pairs_in_observations": len(positives) if positives or zero else None,
            "confirmed_positive_document_ids": sorted(known_documents),
            "confirmed_positive_document_count": len(known_documents) if known_documents or zero else None,
            "scopes": scope_reports,
        }
        combined_positive.update(positives)
    all_zero = all(item["status"] == "verified_zero" for item in details.values())
    return len(combined_positive) if combined_positive or all_zero else None, details


def priority_for(level: str, observations: list[dict], ranking_ready: bool = False) -> str | None:
    official = official_attestations(level, observations)
    documents = {item["document_id"] for item in official if item["document_id"]}
    if len(documents) >= 2:
        return "P1"
    if official:
        return "P2"
    if any(item["kind"] in {"corpus", "textbook"} and item["match_status"] == "verified"
           and item.get("supports_core") is True for item in observations):
        return "P3"
    return "P4" if ranking_ready else None


def parse_observation(item: dict, sources: dict, row_index: dict) -> tuple[dict, dict]:
    extra_fields = set(item) - OBSERVATION_FIELDS
    if extra_fields:
        raise ValueError(f"Unsupported exam observation fields: {sorted(extra_fields)}")
    source = sources.get(item["source_id"])
    if not source or source.get("status") != "approved-metadata":
        raise ValueError(f"Unapproved evidence source: {item['source_id']}")
    if item["kind"] != source.get("kind") or item["kind"] not in EVIDENCE_KINDS:
        raise ValueError(f"Evidence kind differs from metadata for {item['source_id']}")
    if item.get("level") not in (*LEVEL_ORDER, None) or item["match_status"] not in MATCH_STATUSES:
        raise ValueError("Unexpected exam evidence level or match status")
    if item["kind"] in OFFICIAL_KINDS and not item.get("level"):
        raise ValueError("Official exam or sample metadata requires a verified level")
    if not item.get("match_method") or not item.get("scope"):
        raise ValueError("Exam evidence requires a match method and scope")
    for field in ("token_count", "distinct_document_count"):
        count = item.get(field)
        if count is not None and (type(count) is not int or count < 0):
            raise ValueError(f"{field} must be a nonnegative integer or null")
    counts = (item.get("token_count"), item.get("distinct_document_count"))
    if item.get("occurrence") not in {None, "present"}:
        raise ValueError("Explicit occurrence must be present or null")
    if 0 in counts and (item.get("occurrence") == "present" or any(value and value > 0 for value in counts)):
        raise ValueError("Exam observation mixes positive evidence with an explicit zero")
    if item.get("document_id"):
        documents = source.get("documents", {})
        if documents.get(item["document_id"]) != item["level"]:
            raise ValueError("Exam document ID and level require a canonical source mapping")
        if item.get("distinct_document_count") not in {None, 0, 1}:
            raise ValueError("A document-specific observation may count at most one document")
    target = item["target"]
    candidates = row_index.get((target["source_id"], target["original_id"], target["level"]), [])
    if len(candidates) != 1:
        raise ValueError(f"Expected one unambiguous source row for exam evidence target {target}")
    observation = {key: item.get(key) for key in sorted(OBSERVATION_FIELDS - {"target"})}
    observation.update({"url": source["url"], "source_version": source.get("version"),
                        "attribution": source["attribution"]})
    return candidates[0], observation


def attach_exam_evidence(rows: list[dict], inventory: dict) -> int:
    observations = inventory["observations"]
    if not observations and not inventory.get("ranking_ready"):
        return 0
    sources = {source["id"]: source for source in inventory["sources"]}
    row_index = defaultdict(list)
    for row in rows:
        reference = row["provenance"]
        row_index[(reference["source_id"], reference["original_id"], row["level"])].append(row)
    for entry in observations:
        row, observation = parse_observation(entry, sources, row_index)
        if row["exam_evidence"] is None:
            row["exam_evidence"] = []
        if observation not in row["exam_evidence"]:
            row["exam_evidence"].append(observation)
    for row in rows:
        if row["status"] == "valid":
            row["exam_priority"] = priority_for(row["level"], row["exam_evidence"] or [],
                                                 inventory.get("ranking_ready") is True)
    return sum(len(row["exam_evidence"] or []) for row in rows)
