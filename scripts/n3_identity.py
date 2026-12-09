"""Persistent lexical and card identity for successive staging builds."""

from collections import Counter
from copy import deepcopy
from uuid import UUID, uuid5


NAMESPACE = UUID("8d556058-0fd2-4d54-810d-14e5fbabf896")


def identity(kind: str, anchor: str) -> str:
    return uuid5(NAMESPACE, f"{kind}/{anchor}").hex


class Registry:
    def __init__(self, previous: dict | None = None):
        self.data = deepcopy(previous) if previous is not None else {
            "schema_version": 1, "namespace": str(NAMESPACE), "entries": {}, "senses": {},
            "entry_aliases": {}, "sense_aliases": {}, "source_bindings": {},
        }
        if self.data["schema_version"] != 1 or self.data["namespace"] != str(NAMESPACE):
            raise ValueError("Unrecognized lexical identity registry")
        self.validate()

    def anchor(self, kind: str, label: str) -> str:
        aliases = self.data[f"{kind}_aliases"]
        return aliases.get(label, label)

    def assign(self, entry_anchor: str, sense_anchor: str, references: list[str]) -> tuple[str, dict]:
        entry_anchor = self.anchor("entry", entry_anchor)
        sense_anchor = self.anchor("sense", sense_anchor)
        binding = {"entry_anchor": entry_anchor, "sense_anchor": sense_anchor}
        for reference in references:
            previous = self.data["source_bindings"].get(reference)
            if previous and previous != binding:
                raise ValueError(f"Explicit identity migration required for {reference}")
        entry_id = self.data["entries"].setdefault(entry_anchor, "jvd-e-" + identity("entry", entry_anchor))
        sense_id = "jvd-s-" + identity("sense", sense_anchor)
        sense = self.data["senses"].setdefault(sense_anchor, {
            "sense_id": sense_id, "entry_id": entry_id, "anki_guid": identity("anki", sense_id)[:20],
        })
        if sense["entry_id"] != entry_id:
            raise ValueError(f"Identity alias crosses entries for {sense_anchor}")
        for reference in references:
            self.data["source_bindings"][reference] = binding
        return entry_id, sense

    def validate(self) -> None:
        entry_ids = set(self.data["entries"].values())
        senses = list(self.data["senses"].values())
        if len(entry_ids) != len(self.data["entries"]) or any(sense["entry_id"] not in entry_ids for sense in senses):
            raise ValueError("Duplicate or invalid persistent entry identity")
        for field in ("sense_id", "anki_guid"):
            if any(count > 1 for count in Counter(sense[field] for sense in senses).values()):
                raise ValueError(f"Duplicate persistent {field}")
        for kind in ("entry", "sense"):
            registered = self.data["entries"] if kind == "entry" else self.data["senses"]
            for label, canonical in self.data[f"{kind}_aliases"].items():
                if label in registered or canonical not in registered:
                    raise ValueError(f"Identity alias must point directly to an existing {kind} anchor")
        for binding in self.data["source_bindings"].values():
            entry_id = self.data["entries"].get(binding["entry_anchor"])
            sense = self.data["senses"].get(binding["sense_anchor"], {})
            if not entry_id or sense.get("entry_id") != entry_id:
                raise ValueError("Source binding violates the owning lexical identity")
