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

    def canonical_anchors(self, entry_anchor: str, sense_anchor: str) -> tuple[str, str]:
        return self.anchor("entry", entry_anchor), self.anchor("sense", sense_anchor)

    def source_anchors(self, reference: str, *, recovery: bool = False) -> tuple[str, str]:
        primary, recovered = f"source:{reference}", f"other-level:{reference}"
        entry = next((anchor for anchor in (primary, recovered) if anchor in self.data["entries"]),
                     recovered if recovery else primary)
        return entry, entry + ":source-sense"

    def assign(self, entry_anchor: str, sense_anchor: str, references: list[str]) -> tuple[str, dict]:
        entry_anchor, sense_anchor = self.canonical_anchors(entry_anchor, sense_anchor)
        if sense_anchor in self.data.get("retired_senses", {}):
            raise ValueError(f"Retired sense {sense_anchor} requires corroboration of its active target")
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
            if not entry_id or sense.get("entry_id") != entry_id or binding["sense_anchor"] in self.data.get("retired_senses", {}):
                raise ValueError("Source binding violates the owning lexical identity")
        retired = self.data.get("retired_senses", {})
        for anchor, target in retired.items():
            if anchor not in self.data["senses"] or target not in self.data["senses"] or target in retired:
                raise ValueError("Retirement must retain its original sense and directly reference an active sense")

    def migrate(self, decision: dict) -> None:
        """Apply a reviewed data-only migration. No Anki collection is opened."""
        transaction = Registry(self.data)
        transaction._apply_migration(decision)
        transaction.validate()
        self.data = transaction.data

    def _apply_migration(self, decision: dict) -> None:
        required = {"id", "kind", "from_sense", "to_entry", "to_sense", "sources", "reviewer", "evidence"}
        if (set(decision) != required
                or any(not isinstance(decision[key], str) or not decision[key].strip() for key in required - {"sources"})):
            raise ValueError("Identity migration requires explicit anchors, source bindings and review evidence")
        history = self.data.setdefault("migrations", [])
        if any(event["id"] == decision["id"] for event in history):
            raise ValueError("Identity migration ID has already been applied")
        origin, target = decision["from_sense"], decision["to_sense"]
        senses, bindings = self.data["senses"], self.data["source_bindings"]
        retired = self.data.get("retired_senses", {})
        if (origin not in senses or origin in retired or origin == target
                or not origin.startswith(("source:", "other-level:")) or target in retired):
            raise ValueError("Identity migration requires an active provisional origin and a distinct active target")
        current = {ref for ref, binding in bindings.items() if binding["sense_anchor"] == origin}
        sources = decision["sources"]
        if (not isinstance(sources, list) or not sources or not all(isinstance(ref, str) for ref in sources)
                or len(set(sources)) != len(sources)
                or not set(sources) <= current):
            raise ValueError("Identity migration conflicts with the registered source bindings")

        operation = decision["kind"]
        destination, target = self.canonical_anchors(decision["to_entry"], target)
        if operation == "merge":
            if (set(sources) != current or not target.startswith("jmdict:") or target not in senses
                    or target in retired or any(value == origin for value in retired.values())):
                raise ValueError("Merge requires every source binding and an existing active dictionary sense")
            self.data.setdefault("retired_senses", {})[origin] = target
            schedule = "target_guid_keeps_its_schedule_preserve_retired_card_pending_owner_approval"
        elif operation == "split":
            if set(sources) == current or target in senses:
                raise ValueError("Split requires a proper subset of source bindings and a fresh sense anchor")
            schedule = "origin_guid_keeps_its_schedule_new_sense_gets_new_guid"
        else:
            raise ValueError("Unknown identity migration kind")
        _, survivor = self.assign(destination, target, [])
        for reference in sources:
            bindings[reference] = {"entry_anchor": destination, "sense_anchor": target}
        history.append({**decision, "to_entry": destination, "to_sense": target,
                        "sources": sorted(sources), "from_guid": senses[origin]["anki_guid"],
                        "to_guid": survivor["anki_guid"], "collection_policy": schedule})
