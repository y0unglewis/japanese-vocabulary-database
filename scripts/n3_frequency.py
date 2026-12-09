"""Project independently licensed Japanese surface-form frequencies for new cards."""

import gzip
from pathlib import Path

from scripts.support_inputs import verify_file


RANKING_METHOD = "wordfreq-exact-ja-surface-competition-rank"
RANKING_VERSION = "1.0.0"
CORE_MIN_ZIPF = 4.0


def frequencies(path: Path | None, pin: dict, targets: set[str]) -> tuple[dict, dict]:
    origin = {"source": "wordfreq", "source_version": pin["version"], "sha256": pin["sha256"],
              "scope": "large_ja surface tokens, competition rank across the Japanese list", "unit": "Zipf",
              "ranking_method": RANKING_METHOD, "ranking_version": RANKING_VERSION,
              "core_min_zipf": CORE_MIN_ZIPF}
    if path is None or not path.is_file():
        return {}, {**origin, "status": "snapshot_unavailable", "corpus_surfaces": None}
    verify_file(path, pin)
    try:
        import msgpack
    except ImportError as error:
        raise ValueError("Install the optional pinned msgpack reader before using the wordfreq snapshot") from error
    with gzip.open(path, "rb") as stream:
        header, *buckets = msgpack.load(stream, raw=False)
    if header != {"format": "cB", "version": 1}:
        raise ValueError("Unexpected wordfreq cBpack format")
    index = 0
    result = {}
    for bucket, surfaces in enumerate(buckets):
        hits = targets.intersection(surfaces)
        for term in sorted(hits):
            if term in result:
                raise ValueError(f"Duplicate frequency surface: {term}")
            result[term] = {**origin, "surface": term, "zipf": (900 - bucket) / 100,
                            "rank": index + 1, "application": "surface_only"}
        index += len(surfaces)
    return result, {**origin, "status": "verified", "bytes": pin["bytes"], "corpus_surfaces": index}


def apply_frequency(senses: list[dict], data: dict) -> None:
    by_surface = {}
    for sense in senses:
        for form in sense["forms"]:
            by_surface.setdefault(form["expression"], set()).add((sense["entry_id"], form["reading"]))
    for sense in senses:
        available = [data[form["expression"]] for form in sense["forms"]
                     if form["expression"] in data and len(by_surface[form["expression"]]) == 1
                     and (sense["n3_evidence_status"] != "licensed_source" or form["n3_evidence_status"] == "licensed_source")]
        frequency = min(available, key=lambda item: (item["rank"], item["surface"])) if available else None
        sense["frequency"] = frequency
        sense["priority"] = ("P3" if frequency["zipf"] >= CORE_MIN_ZIPF else "P4") if (
            frequency and sense["n3_evidence_status"] == "licensed_source") else None
