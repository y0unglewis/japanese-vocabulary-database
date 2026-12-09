"""Verify both sides of example pairs against pinned Tatoeba text and links."""

import bz2
from collections import Counter, defaultdict
from pathlib import Path
import re
import unicodedata

from scripts.coverage_metrics import BEBOP, report_row_ref
from scripts.vocabulary_rows import WEB_TYPOGRAPHY


LICENSE_URLS = {"CC-BY-2.0-FR": "https://creativecommons.org/licenses/by/2.0/fr/",
                "CC0-1.0": "https://creativecommons.org/publicdomain/zero/1.0/"}
SENTENCE_URL = re.compile(r"https://tatoeba\.org/(?:en/)?sentences/show/([1-9][0-9]*)")
RUBY_MARKUP = re.compile(r"\[([^\[\]|]+)\|[^\[\]|]+\]")


def sentence_id(value) -> int | None:
    return int(str(value)) if re.fullmatch(r"[1-9][0-9]*", str(value)) else None


def declared_id(source: dict, field: str, link: str) -> int | None:
    number = sentence_id(source.get(field))
    url = source.get(link)
    if url:
        match = SENTENCE_URL.fullmatch(url)
        if not match or number != int(match[1]):
            return None
    return number


def claimed_pair(example: dict, source_id: str, notices: dict) -> tuple[int | None, int | None, str | None]:
    claim = example["source"] or {}
    if source_id == "openjlpt":
        return declared_id(claim, "tatoeba_id", "url"), None, None
    if source_id == BEBOP:
        notice = notices.get(claim.get("sourceId"), {})
        if (claim.get("generated") or claim.get("attributionStatus") in {
            "ai-written", "japanese-sourced-english-ai-translated"
        } or not notice.get("license", "").startswith(("CC-BY-2.0-FR", "CC BY 2.0 FR"))):
            return None, None, "source_not_verified_tatoeba_text"
        japanese_id = declared_id(claim, "japaneseId", "japaneseUrl")
        english_id = declared_id(claim, "englishId", "englishUrl")
        if not japanese_id or (claim.get("englishId") or claim.get("englishUrl")) and not english_id:
            return japanese_id, english_id, "conflicting_or_invalid_sentence_pointer"
        return japanese_id, english_id, None
    return None, None, "source_not_verified_tatoeba_text"


def equivalent_text(value: str, *, markup: bool = False) -> str:
    if markup:
        value = RUBY_MARKUP.sub(r"\1", value).replace("{{", "").replace("}}", "")
    return unicodedata.normalize("NFC", value).strip().translate(WEB_TYPOGRAPHY)


def load_links(path: Path, wanted: set[int]) -> dict[int, set[int]]:
    links = defaultdict(set)
    with bz2.open(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            japanese, english = map(int, line.split("\t"))
            if japanese in wanted:
                links[japanese].add(english)
    return links


def load_sentences(directory: Path, language: str, wanted: set[int]) -> dict:
    cc0 = {}
    with bz2.open(directory / f"{language}_sentences_CC0.tsv.bz2", "rt", encoding="utf-8") as stream:
        for line in stream:
            raw_id, raw_language, text, _ = line.rstrip("\n").split("\t")
            number = int(raw_id)
            if number in wanted and raw_language == language:
                cc0[number] = text
    sentences = {}
    with bz2.open(directory / f"{language}_sentences_detailed.tsv.bz2", "rt", encoding="utf-8") as stream:
        for line in stream:
            raw_id, remainder = line.rstrip("\n").split("\t", 1)
            number = int(raw_id)
            if number not in wanted:
                continue
            raw_language, text, author, _, _ = remainder.split("\t")
            if raw_language != language or (number in cc0 and cc0[number] != text):
                continue
            license_id = "CC0-1.0" if number in cc0 else "CC-BY-2.0-FR"
            if license_id == "CC-BY-2.0-FR" and author.strip().lower() in {"", "\\n", "null", "\\null"}:
                continue
            url = f"https://tatoeba.org/sentences/show/{number}"
            sentences[number] = {"id": number, "url": url, "text": text, "license": license_id,
                                 "license_url": LICENSE_URLS[license_id], "attribution": author.strip() or url}
    return sentences


def verify_pair(example: dict, source_id: str, pointers: tuple, japanese: dict, english: dict,
                links: dict) -> tuple[dict | None, str]:
    japanese_id, english_id, problem = pointers
    if problem:
        return None, problem
    if not example["ja"] or not example["en"]:
        return None, "incomplete_example_pair"
    if japanese_id not in japanese:
        return None, "japanese_sentence_or_attribution_unverified"
    japanese_record = japanese[japanese_id]
    if equivalent_text(japanese_record["text"]) != equivalent_text(example["ja"], markup=source_id == BEBOP):
        return None, "japanese_text_differs_from_snapshot"
    expected_translation = equivalent_text(example["en"], markup=source_id == BEBOP)
    candidates = links.get(japanese_id, set())
    if english_id:
        candidates = candidates & {english_id}
    matches = [english[number] for number in sorted(candidates) if number in english
               and equivalent_text(english[number]["text"]) == expected_translation]
    if len(matches) != 1:
        return None, "english_translation_or_link_unverified" if not matches else "english_sentence_id_ambiguous"
    return {"japanese": japanese_record, "english": matches[0]}, "verified"


def audit_examples(rows: list[dict], directory: Path, pin: dict | None, notices: dict) -> tuple[list[dict], list[dict]]:
    inputs = [(row, example, claimed_pair(example, row["provenance"]["source_id"], notices))
              for row in rows for example in row["examples"] or []]
    japanese, english, links = {}, {}, {}
    if pin:
        wanted = {pointers[0] for _, _, pointers in inputs if pointers[0] and not pointers[2]}
        links = load_links(directory / "jpn-eng_links.tsv.bz2", wanted)
        japanese = load_sentences(directory, "jpn", wanted)
        english_ids = {number for numbers in links.values() for number in numbers}
        english = load_sentences(directory, "eng", english_ids)

    entries = []
    bucket_counts = defaultdict(Counter)
    for row, example, pointers in inputs:
        source_id = row["provenance"]["source_id"]
        proof, reason = (verify_pair(example, source_id, pointers, japanese, english, links)
                         if pin else (None, "verification_snapshot_missing"))
        example["license_status"] = "verified" if proof else "needs_review"
        example["license_reason"] = reason
        if proof:
            example["license_proof"] = {"snapshot_version": pin["version"], **proof}
        elif "example_license_review" not in row["issues"]:
            row["issues"].append("example_license_review")
            row["review_status"] = "needs_review"
        entries.append({**report_row_ref(row), "source_example_position": example["source_position"],
                        "source_example_id": example.get("source_example_id"), "status": example["license_status"],
                        "reason": reason, "japanese_id": proof["japanese"]["id"] if proof else pointers[0],
                        "english_id": proof["english"]["id"] if proof else pointers[1]})
        bucket_counts[(row["level"], source_id)][reason] += 1
    summary = [{"level": level, "source": source_id, "input_pairs": counts.total(),
                "verified_pairs": counts["verified"], "held_pairs": counts.total() - counts["verified"],
                "reasons": dict(sorted(counts.items()))} for (level, source_id), counts in bucket_counts.items()]
    return entries, summary


def shareable_example(example: dict) -> dict | None:
    proof = example.get("license_proof")
    if not proof or example["license_status"] != "verified":
        return None
    return {**{key: value for key, value in example.items() if key not in {"license_proof", "source"}},
            "ja": proof["japanese"]["text"], "en": proof["english"]["text"],
            "source": {"provider": "Tatoeba", "snapshot_version": proof["snapshot_version"],
                       "japanese": {key: value for key, value in proof["japanese"].items() if key != "text"},
                       "english": {key: value for key, value in proof["english"].items() if key != "text"},
                       "upstream_example_source_id": (example["source"] or {}).get("sourceId"),
                       "upstream_edits": (example["source"] or {}).get("changes")}}
