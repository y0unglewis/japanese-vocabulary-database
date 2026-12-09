"""Describe lexical front collisions and reject indistinguishable exported prompts."""

from collections import defaultdict
import unicodedata

from scripts.vocabulary_rows import fold_reading, normalize_text


def inventory_collisions(entries: list[dict]) -> dict:
    written, readings, pairs, same_face = defaultdict(set), defaultdict(set), defaultdict(set), defaultdict(set)
    for entry in entries:
        for sense in entry["senses"]:
            for form in sense["forms"]:
                if form["n3_evidence_status"] != "licensed_source":
                    continue
                expression, reading = form["expression"], form["reading_key"]
                identifier = sense["sense_id"]
                written[expression].add(identifier)
                readings[reading].add(identifier)
                pairs[expression, reading].add(identifier)
                if normalize_text(expression) == normalize_text(form["reading"]):
                    same_face[expression, reading].add(identifier)

    def report(groups: dict, minimum: int) -> list[dict]:
        return [{"key": list(key) if isinstance(key, tuple) else key, "sense_ids": sorted(ids)}
                for key, ids in sorted(groups.items()) if len(ids) >= minimum]

    shared_modes = defaultdict(set)
    for expression, ids in written.items():
        key = fold_reading(expression)
        if key in readings:
            shared_modes[key].update(ids | readings[key])
    return {"ambiguous_expressions": report(written, 2), "ambiguous_readings": report(readings, 2),
            "ambiguous_expression_reading_pairs": report(pairs, 2), "identical_faces": report(same_face, 1),
            "cross_mode_faces": report(shared_modes, 2)}


def cue_key(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def prototype_fronts(cards: list[dict]) -> dict:
    """Require reviewed, distinct cues for each collision in a proposed note batch."""
    groups = {kind: defaultdict(list) for kind in ("kanji", "kana", "listening")}
    redundant = []
    kana_visual = defaultdict(list)
    for card in cards:
        written, reading = normalize_text(card["Expression"]), normalize_text(card["Reading"])
        groups["kanji"][written].append(card)
        if written == reading:
            redundant.append(card["anki_guid"])
        else:
            groups["kana"][fold_reading(reading)].append(card)
            kana_visual[reading].append(card)
        groups["listening"][fold_reading(reading)].append(card)
    mixed = defaultdict(list)
    for written, members in groups["kanji"].items():
        if written in kana_visual:
            mixed[written] = members + kana_visual[written]
    groups["mixed_visual"] = mixed
    collisions = {}
    for kind, keys in groups.items():
        collisions[kind] = []
        for front, members in sorted(keys.items()):
            if len(members) < 2:
                continue
            cues = [cue_key(item["ContextCue"]) for item in members]
            if not all(cues) or len(set(cues)) != len(cues):
                raise ValueError(f"Indistinguishable {kind} front {front!r}; use different reviewed context cues")
            collisions[kind].append({"front": front, "notes": [{"guid": item["anki_guid"], "cue": item["ContextCue"]}
                                                               for item in sorted(members, key=lambda card: card["anki_guid"])]})
    return {"surface_groups_requiring_cues": collisions,
            "remaining_indistinguishable_fronts": 0, "redundant_kana_suppressed": sorted(redundant)}
