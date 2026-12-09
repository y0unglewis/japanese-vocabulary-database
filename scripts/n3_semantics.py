"""Conservative sense adjudication and an independent screen for licensed examples."""

import re
import unicodedata


STOP_WORDS = frozenset("a an and as at be by for from had has have in is it of on one or s someone something the their them they this to up was were with you your".split())
GODAN_FORMS = {"う": "わいっ", "く": "かきい", "ぐ": "がぎい", "す": "さしし", "つ": "たちっ",
               "ぬ": "なにん", "ぶ": "ばびん", "む": "まみん", "る": "らりっ"}


def gloss_parts(value: str) -> list[str]:
    parts, start, depth = [], 0, 0
    for end, char in enumerate(value):
        if char in "(（":
            depth += 1
        elif char in ")）":
            depth = max(0, depth - 1)
        elif char in ",;|，；" and depth == 0:
            if fragment := value[start:end].strip():
                parts.append(fragment)
            start = end + 1
    if fragment := value[start:].strip():
        parts.append(fragment)
    return parts or [value]


def strict_gloss(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold().replace("’", "'")
    return " ".join(value.strip(" .").split()).removeprefix("to ")


def gloss_phrases(values) -> frozenset[str]:
    phrases = set()
    for value in values or ():
        value = unicodedata.normalize("NFKC", value).casefold().replace("’", "'")
        value = re.sub(r"\([^)]*\)", " ", value)
        for phrase in re.split(r"[,;|]", value):
            cleaned = " ".join(re.findall(r"[a-z0-9']+", phrase)).removeprefix("to ")
            if cleaned:
                phrases.add(cleaned)
    return frozenset(phrases)


def select_sense(row: dict, matches: list[dict], override: dict | None = None) -> tuple[dict | None, str]:
    hint = row.get("jmdict") or {}
    if override:
        if row["en_glosses"] != override["expected_glosses"]:
            raise ValueError(f"Lexical correction no longer applies to {row['row_id']}")
        options = [match for match in matches if (match["entry_id"], match["ordinal"]) == tuple(override["sense"])]
        if len(options) != 1:
            raise ValueError(f"The correction does not have a reading-compatible sense for {row['row_id']}")
        return options[0], "ai_reviewed_correction"
    if hint.get("entry_id"):
        matches = [match for match in matches if match["entry_id"] == hint["entry_id"]]
    claimed = gloss_phrases(row["en_glosses"])
    aligned = [(match, claimed.intersection(gloss_phrases(match["glosses"]))) for match in matches]
    confirmed = [(match, overlap) for match, overlap in aligned if overlap]
    if len(confirmed) == 1:
        match, _ = confirmed[0]
        if hint.get("sense_index") and match["ordinal"] != hint["sense_index"]:
            return None, "dictionary_sense_index_disagrees"
        return match, "dictionary_restrictions_and_gloss_agreement"
    return None, "ambiguous_dictionary_senses" if confirmed else "no_clear_dictionary_gloss_match"


def adjudicate_glosses(row: dict, matches: list[dict], selected: dict | None, override: dict | None) -> tuple[list, list]:
    """Keep original fields, with stricter evidence for each constituent claim."""
    by_phrase = {}
    links = []
    selected_key = (selected["entry_id"], selected["ordinal"]) if selected else None
    loose_source = gloss_phrases(row["en_glosses"])
    for match in matches:
        key = match["entry_id"], match["ordinal"]
        if key == selected_key or loose_source.intersection(gloss_phrases(match["glosses"])):
            links.append(list(key))
        for gloss in match["glosses"]:
            for part in gloss_parts(gloss):
                if label := strict_gloss(part):
                    by_phrase.setdefault(label, set()).add(key)
    held = {strict_gloss(gloss) for gloss in (override or {}).get("held_glosses", [])}
    claims = []
    for position, original in enumerate(row["en_glosses"], 1):
        parts = []
        for fragment in gloss_parts(original):
            label = strict_gloss(fragment)
            sources = by_phrase.get(label, set())
            if label in held:
                status, basis = "conflicting", "ai_reviewed_rejection"
            elif selected_key in sources:
                status, basis = "matched", "exact_qualified_gloss"
            elif selected_key and sources:
                status, basis = "conflicting", "compatible_alternative_sense"
            else:
                status, basis = "unassigned", "no_unique_supported_assignment"
            parts.append({"text": fragment, "status": status, "basis": basis,
                          "dictionary_senses": [list(key) for key in sorted(sources)]})
        claims.append({"position": position, "original": original, "parts": parts})
    return claims, sorted(links)


def content_words(value: str) -> set[str]:
    words = set(re.findall(r"[a-z]+", value.casefold())) - STOP_WORDS
    cues = set()
    for word in words:
        if len(word) > 5 and word.endswith("ing"):
            word = word[:-3]
        elif len(word) > 5 and word.endswith("ed"):
            word = word[:-2]
        elif len(word) > 4 and word.endswith("s"):
            word = word[:-1]
        if len(word) >= 3:
            cues.add(word)
    return cues


def observed_form(text: str, expression: str, verb_group: str | None) -> str | None:
    expression = expression.strip(" ～〜~")
    if len(expression) < 2:
        return None
    if expression in text:
        return "dictionary_form"
    if not verb_group or not expression:
        return None
    stem, ending = expression[:-1], expression[-1]
    if verb_group == "ichidan" and ending == "る":
        pattern = re.escape(stem) + r"(?:た|て|ない|ます|ました|られ|させ|よう)"
    elif verb_group == "godan" and ending in GODAN_FORMS:
        negative, polite, contracted = GODAN_FORMS[ending]
        if expression.endswith("行く"):
            contracted = "っ"
        pattern = re.escape(stem) + rf"(?:{negative}(?:ない|なかった)|{polite}(?:ます|ました|ません)|{contracted}[てたでだ])"
    else:
        return None
    return "common_inflection" if re.search(pattern, text) else None


def screen_example(example: dict, row: dict, sense: dict, alternatives: list[dict]) -> tuple[str, str]:
    if not observed_form(example["ja"], row["expression"], sense["verb_group"]):
        return "held", "japanese_surface_or_recognized_inflection_missing"
    translated = content_words(example["en"])
    cue = set().union(*(content_words(gloss) for gloss in sense["en_glosses"])) & translated
    if not cue:
        return "held", "english_translation_needs_sense_review"
    chosen = sense["dictionary"] or {}
    for other in alternatives:
        if (other["entry_id"], other["ordinal"]) == (chosen.get("entry_id"), chosen.get("ordinal")):
            continue
        competing_cues = set().union(*(content_words(gloss) for gloss in other["glosses"])) & translated
        if competing_cues:
            return "held", "translation_cues_overlap_multiple_senses"
    if chosen:
        return "alignment_candidate", "observed_japanese_form_and_unique_translation_cue"
    return "held", "source_sense_requires_dictionary_or_semantic_review"
