"""Find reading-compatible JMdict pointers for vocabulary missing from licensed staging."""

from collections import defaultdict
import gzip
from pathlib import Path
from xml.etree import ElementTree

from scripts.vocabulary_rows import fold_reading, normalize_text


def dictionary_targets(keys: set[tuple[str, str]]) -> dict:
    targets = defaultdict(list)
    for form, reading in sorted(keys):
        if reading.startswith("〜"):
            pair = (form.lstrip("〜～~ "), reading[1:])
            rule = "suffix"
        elif reading.endswith("〜"):
            pair = (form.rstrip("〜～~ "), reading[:-1])
            rule = "prefix"
        else:
            pair, rule = (form, reading), "exact"
        targets[pair].append(((form, reading), rule))
    return targets


def matching_pairs(entry):
    forms = [form.text for form in entry.findall("k_ele/keb") if form.text]
    for reading in entry.findall("r_ele"):
        kana = reading.findtext("reb")
        reading_key = fold_reading(kana)
        if not reading_key:
            continue
        restrictions = {form.text for form in reading.findall("re_restr")}
        kana_only = reading.find("re_nokanji") is not None
        if not kana_only:
            for form in forms:
                if not restrictions or form in restrictions:
                    yield (normalize_text(form), reading_key), "spelling_and_reading"
        usually_kana = any("usually written using kana" in (item.text or "").lower()
                           for item in entry.findall("sense/misc"))
        if kana_only or not forms or usually_kana:
            yield (normalize_text(kana), reading_key), "kana_form"


def dictionary_candidates(path: Path, keys: set[tuple[str, str]]) -> tuple[dict, int]:
    targets = dictionary_targets(keys)
    results = defaultdict(set)
    scanned = 0
    with gzip.open(path, "rb") as stream:
        parser = ElementTree.iterparse(stream, events=("start", "end"))
        _, root = next(parser)
        if root.tag != "JMdict":
            raise ValueError("Expected a JMdict XML export")
        for event, entry in parser:
            if event != "end" or entry.tag != "entry":
                continue
            scanned += 1
            dictionary_id = int(entry.findtext("ent_seq"))
            positions = {(position.text or "").lower() for position in entry.findall("sense/pos")}
            for pair, relation in matching_pairs(entry):
                for key, rule in targets.get(pair, ()):
                    if rule == "exact":
                        results[key].add((dictionary_id, relation))
                    elif any(rule in position or (rule == "suffix" and position == "counter") for position in positions):
                        results[key].add((dictionary_id, "compatible_" + rule + "_notation"))
            root.clear()
    return {key: [{"entry_id": identifier, "match_type": relation} for identifier, relation in sorted(matches)]
            for key, matches in results.items()}, scanned
