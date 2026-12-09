"""Normalize source rows without deciding lexical identity or JLPT level."""

from collections import Counter, defaultdict
import hashlib
import json
import re
import unicodedata
from urllib.parse import urlsplit


HALFWIDTH_KANA = re.compile(r"[\uff61-\uff9f]+")
KATAKANA_TO_HIRAGANA = str.maketrans({
    **{chr(code): chr(code - 0x60) for code in range(0x30A1, 0x30F7)},
    "ヽ": "ゝ", "ヾ": "ゞ",
})
WEB_TYPOGRAPHY = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"'})
KANA_MARKS = frozenset("ゝゞヽヾー・\u3099\u309a ")
AFFIX_MARKS = frozenset("〜～~")
READING_ANNOTATION = frozenset("〜～~;；/／、,，()（）[]［］")


def normalize_text(value) -> str | None:
    if not isinstance(value, str):
        return None
    value = HALFWIDTH_KANA.sub(lambda match: unicodedata.normalize("NFKC", match[0]), value)
    return " ".join(unicodedata.normalize("NFC", value).split()) or None


def fold_reading(value) -> str | None:
    value = normalize_text(value)
    return value.translate(KATAKANA_TO_HIRAGANA) if value else None


def is_kana_letter(character: str) -> bool:
    return character in "ゟヿ" or unicodedata.name(character, "").startswith(
        ("HIRAGANA LETTER ", "KATAKANA LETTER ", "HENTAIGANA LETTER ")
    )


def is_kana_reading(text: str | None) -> bool:
    return bool(text and any(map(is_kana_letter, text))
                and all(character in KANA_MARKS or is_kana_letter(character) for character in text))


def validate_reading(display: str | None) -> tuple[dict, str | None]:
    folded = fold_reading(display)
    if folded is None:
        return {"status": "unverified", "kind": None, "reason": "missing_reading"}, None
    if is_kana_reading(folded):
        return {"status": "valid", "kind": "kana", "reason": None}, folded
    if sum(character in AFFIX_MARKS for character in folded) == 1:
        if folded[0] in AFFIX_MARKS and is_kana_reading(folded[1:].strip()):
            return {"status": "valid", "kind": "suffix_notation", "reason": "affix_placeholder"}, "〜" + folded[1:].strip()
        if folded[-1] in AFFIX_MARKS and is_kana_reading(folded[:-1].strip()):
            return {"status": "valid", "kind": "prefix_notation", "reason": "affix_placeholder"}, folded[:-1].strip() + "〜"
    if (any(character in READING_ANNOTATION for character in folded) and any(map(is_kana_letter, folded))
            and all(character in KANA_MARKS or character in READING_ANNOTATION or is_kana_letter(character)
                    for character in folded)):
        return {"status": "unverified", "kind": None, "reason": "reading_annotation_needs_review"}, None
    return {"status": "abnormal", "kind": None, "reason": "reading_contains_non_kana"}, None


def normalize_list(values) -> list[str] | None:
    if not isinstance(values, list):
        return None
    return list(dict.fromkeys(text for value in values if (text := normalize_text(value)))) or None


def stable_id(source_id: str, original_id: str) -> str:
    identity = json.dumps([source_id, original_id], ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(identity.encode("utf-8")).hexdigest()[:32]


def website_signature(expression: str, reading: str | None, meaning: str) -> tuple:
    folded = fold_reading(reading or expression)
    if not reading and not is_kana_reading(folded):
        raise ValueError("Bebop web omitted the reading of a non-kana expression")
    return normalize_text(expression), folded, normalize_text(meaning).translate(WEB_TYPOGRAPHY).casefold()


def corroborate_website(packs: dict, website: dict) -> tuple[dict, dict]:
    """Compare multiplicities and keep all possible page URLs for identical signatures."""
    comparisons = {}
    web_urls = {}
    for level, entries in packs.items():
        web_by_signature = defaultdict(list)
        for row in website[level]:
            signature = website_signature(row["word"], row.get("reading"), row["meaning"])
            href = urlsplit(row["href"])
            if href.scheme or href.netloc or not re.fullmatch(r"/words/[\w%+.-]+", href.path):
                raise ValueError(f"Invalid public Bebop word page: {row['href']}")
            web_by_signature[signature].append("https://bebopjapanese.com" + href.path)
        pack_signatures = [(row["id"], website_signature(row["text"], row["reading"], row["meaning"]))
                           for row in entries]
        web_counts = Counter({key: len(urls) for key, urls in web_by_signature.items()})
        pack_counts = Counter(signature for _, signature in pack_signatures)
        if len({word_id for word_id, _ in pack_signatures}) != len(pack_signatures):
            raise ValueError(f"{level}: repeated Bebop word IDs")
        comparisons[level] = {
            "extension_rows": len(entries), "web_rows": len(website[level]),
            "matching_rows": sum((pack_counts & web_counts).values()),
            "extension_only_rows": sum((pack_counts - web_counts).values()),
            "web_only_rows": sum((web_counts - pack_counts).values()),
            "web_reading_omitted_for_kana": sum(not row.get("reading") for row in website[level]),
        }
        for original_id, signature in pack_signatures:
            if pack_counts[signature] == web_counts[signature]:
                web_urls[(level, original_id)] = sorted(set(web_by_signature[signature]))
    return comparisons, web_urls


def examples_for(row: dict, source_id: str) -> list[dict] | None:
    examples = []
    for position, example in enumerate(row.get("examples") or [], 1):
        if not isinstance(example, dict):
            continue
        if source_id == "openjlpt":
            japanese_id = example.get("tatoeba_id")
            examples.append({
                "ja": example.get("ja"), "en": example.get("en"), "vi": None,
                "furigana": example.get("furigana"), "sense_id": None, "source_position": position,
                "source": {"tatoeba_id": japanese_id,
                           "url": f"https://tatoeba.org/sentences/show/{japanese_id}" if japanese_id else None},
            })
        elif source_id == "bebop-extension":
            examples.append({
                "ja": example.get("japanese"), "en": example.get("english"), "vi": None,
                "source_example_id": example.get("id"), "sense_id": None, "source_position": position,
                "source": example.get("source"),
            })
    return examples or None


def normalized_row(raw, reference: dict) -> dict:
    row = raw if isinstance(raw, dict) else {}
    source_id = reference["source_id"]
    original_id = None
    classification = None
    dictionary = None
    if source_id == "openjlpt":
        original_id = row.get("id")
        expression, reading = row.get("word"), row.get("reading")
        english, pos = row.get("meanings"), row.get("pos")
        if row.get("jmdict_id"):
            dictionary = {"entry_id": row["jmdict_id"], "sense_index": None}
    elif source_id == "open-anki-jlpt":
        original_id = row.get("guid")
        expression, reading = row.get("expression"), row.get("reading")
        english, pos = [row.get("meaning")], None
    elif source_id == "bebop-extension":
        original_id = row.get("id")
        expression, reading = row.get("text"), row.get("reading")
        english, pos = [row.get("meaning")], [row.get("part")]
        classification = row.get("classification")
        if (link := row.get("dictionary")) and link.get("entryId"):
            dictionary = {"entry_id": int(link["entryId"]), "sense_index": link.get("sense"),
                          "source_id": link.get("sourceId")}
    else:
        raise ValueError(f"No adapter for {source_id}")
    expression = normalize_text(expression)
    reading_display = normalize_text(reading)
    reading_validation, reading_key = validate_reading(reading_display)
    english, pos = normalize_list(english), normalize_list(pos)
    original_id = original_id if isinstance(original_id, str) and original_id.strip() else None
    issues = []
    declared_level = row.get("level") if source_id == "openjlpt" else (classification or {}).get("level")
    if declared_level and declared_level != reference["level"]:
        issues.append("file_level_differs_from_row")
    if not isinstance(raw, dict) or None in row:
        issues.append("invalid_row_structure")
    if any(value and any(unicodedata.category(character) == "Cc" for character in value)
           for value in (expression, reading_display)):
        issues.append("control_character_in_lexical_fields")
    if any(value is None for value in (original_id, expression, english)):
        issues.append("missing_required_field")
    if reading_validation["status"] != "valid":
        issues.append(reading_validation["reason"])
    status = "unresolved" if issues else "valid"
    if reading_validation["reason"] == "affix_placeholder":
        issues.append("reading_affix_notation")
    key = (expression, reading_key) if status == "valid" else None
    row_ref = {**reference, "original_id": original_id, "declared_level": declared_level}
    return {
        "row_id": f"{source_id}:{reference['level']}:{reference['row_number']}",
        "source_record_id": stable_id(source_id, original_id) if original_id else None,
        "entry_id": None, "anki_guid": None, "level": reference["level"], "status": status,
        "expression": expression, "reading": reading_display, "reading_validation": reading_validation,
        "comparison_key": key,
        "en_glosses": english, "vi_glosses": None, "pos": pos, "verb_group": None, "transitivity": None,
        "other_forms": normalize_list(row.get("other_forms")),
        "other_readings": normalize_list(row.get("other_readings")), "jmdict": dictionary,
        "examples": examples_for(row, source_id) if reference["level"] != "N1" else None,
        "classification": classification,
        "frequency": None, "frequency_rank": None, "textbook_tags": None,
        "exam_evidence": None, "exam_priority": None,
        "review_status": "needs_review" if issues else "unreviewed", "issues": issues,
        "provenance": row_ref, "raw": raw,
    }
