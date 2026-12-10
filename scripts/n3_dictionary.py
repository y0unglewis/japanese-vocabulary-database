"""Read the pinned JMdict senses that license particular expression and reading pairs."""

from collections import defaultdict
import gzip
import re
from pathlib import Path
from xml.etree import ElementTree

from scripts.jmdict_candidates import dictionary_targets
from scripts.vocabulary_rows import fold_reading, normalize_text


def pair_forms(entry):
    written = [text for node in entry.findall("k_ele/keb") if (text := normalize_text(node.text))]
    for node in entry.findall("r_ele"):
        reading = normalize_text(node.findtext("reb"))
        if not reading:
            continue
        restrict = {normalize_text(tag.text) for tag in node.findall("re_restr")}
        kana_only = node.find("re_nokanji") is not None
        if not kana_only:
            for spelling in written:
                if not restrict or spelling in restrict:
                    yield spelling, reading, "written"
        yield reading, reading, "kana_explicit" if kana_only or not written else "kana_usage"


def text_values(node, path: str) -> tuple[str, ...]:
    return tuple(text for child in node.findall(path) if (text := normalize_text(child.text)))


def affix_role(positions: tuple[str, ...], role: str) -> bool:
    return any(re.search(rf"\b{role}\b", part, re.I) or (role == "suffix" and part.lower() == "counter")
               for part in positions)


def matches_for_entry(entry, targets: dict):
    hits = [(form, kana, kind, targets[(form, fold_reading(kana))]) for form, kana, kind in pair_forms(entry)
            if (form, fold_reading(kana)) in targets]
    if not hits:
        return
    dictionary_id = int(entry.findtext("ent_seq"))
    parts = ()
    for ordinal, sense in enumerate(entry.findall("sense"), 1):
        parts = text_values(sense, "pos") or parts
        spellings = text_values(sense, "stagk")
        readings = text_values(sense, "stagr")
        usage = text_values(sense, "misc")
        glosses = tuple(text for gloss in sense.findall("gloss")
                        if gloss.get("{http://www.w3.org/XML/1998/namespace}lang", "eng") == "eng"
                        and (text := normalize_text(gloss.text)))
        if not glosses:
            continue
        for form, kana, kind, target_keys in hits:
            if readings and kana not in readings:
                continue
            if spellings and (kind != "written" or form not in spellings):
                continue
            if kind == "kana_usage" and not any("usually written using kana" in value for value in usage):
                continue
            for key, role in target_keys:
                if role != "exact" and not affix_role(parts, role):
                    continue
                yield key, {"entry_id": dictionary_id, "ordinal": ordinal, "glosses": glosses, "pos": parts,
                            "spelling_restrictions": spellings, "reading_restrictions": readings,
                            "usage": usage, "form_basis": kind if role == "exact" else role}


def audit_dictionary(path: Path | None, keys: set[tuple[str, str]]) -> tuple[dict, int | None]:
    if path is None:
        return {}, None
    targets = dictionary_targets(keys)
    matches = defaultdict(dict)
    scanned = 0
    with gzip.open(path, "rb") as stream:
        xml = ElementTree.iterparse(stream, events=("start", "end"))
        _, root = next(xml)
        if root.tag != "JMdict":
            raise ValueError("Expected the pinned JMdict English XML")
        for event, entry in xml:
            if event == "end" and entry.tag == "entry":
                for key, match in matches_for_entry(entry, targets):
                    matches[key][(match["entry_id"], match["ordinal"])] = match
                root.clear()
                scanned += 1
    return {key: [values[identity] for identity in sorted(values)] for key, values in matches.items()}, scanned


def verb_metadata(positions: tuple[str, ...] | list[str]) -> tuple[str | None, str | None]:
    values = {part.casefold() for part in positions}
    if any("ichidan verb" in part or part.startswith("v1") for part in values):
        group = "ichidan"
    elif any("godan verb" in part or part.startswith("v5") for part in values):
        group = "godan"
    elif any("suru" in part or "kuru verb" in part or part.startswith(("vs", "vk")) for part in values):
        group = "irregular"
    else:
        group = None
    transitive = bool(values & {"vt", "transitive verb", "transitive"})
    intransitive = bool(values & {"vi", "intransitive verb", "intransitive"})
    transitivity = "both" if transitive and intransitive else "transitive" if transitive else "intransitive" if intransitive else None
    return group, transitivity
