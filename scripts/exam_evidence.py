"""Attach approved occurrence metadata to source rows and derive study tiers."""

from collections import defaultdict


LEVEL_ORDER = {"N5": 0, "N4": 1, "N3": 2, "N2": 3, "N1": 4}
OFFICIAL_KINDS = {"official_sample", "official_exam"}
EVIDENCE_KINDS = OFFICIAL_KINDS | {"community_unverified", "corpus", "textbook", "other"}
MATCH_STATUSES = {"verified", "ambiguous", "unverified"}
OBSERVATION_FIELDS = {
    "target", "source_id", "kind", "level", "document_id", "publication_date", "token_count",
    "distinct_document_count", "match_status", "match_method", "scope", "supports_core",
}


def official_attestations(level: str, observations: list[dict]) -> list[dict]:
    return [
        item for item in observations
        if item["kind"] in OFFICIAL_KINDS and item["match_status"] == "verified"
        and item["level"] in LEVEL_ORDER and LEVEL_ORDER[item["level"]] <= LEVEL_ORDER[level]
        and item["token_count"] != 0 and item["distinct_document_count"] != 0
        and (item["document_id"] or (item["token_count"] or 0) > 0
             or (item["distinct_document_count"] or 0) > 0)
    ]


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
    if item.get("document_id"):
        documents = source.get("documents", {})
        if documents.get(item["document_id"]) != item["level"]:
            raise ValueError("Exam document ID and level require a canonical source mapping")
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
