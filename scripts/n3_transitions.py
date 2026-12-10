"""Audit Phase 3 identity changes against the immutable previous handoff."""

from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from scripts.n3_collisions import inventory_collisions
from scripts.package_audit import verify_bundle


def read_baseline(archive: Path, pin: dict) -> dict:
    proof = verify_bundle(archive)
    if proof["sha256"] != pin["sha256"]:
        raise ValueError("Previous Phase 3 handoff does not match the pinned checkpoint")
    with ZipFile(archive) as handoff:
        registry = handoff.read("canonical/identity-registry.json")
        summary = json.loads(handoff.read("summary.json"))
        entries = json.loads(handoff.read("canonical/n3.json"))
        prototype = json.loads(handoff.read("prototype/n3-prototype.json"))
    if summary["handoff_version"] != pin["version"] or sha256(registry).hexdigest() != pin["registry_sha256"]:
        raise ValueError("Previous Phase 3 handoff has the wrong version or identity registry")
    return {"pin": pin, "registry_bytes": registry, "registry": json.loads(registry), "summary": summary,
            "inventory_counts": {key: len(groups) for key, groups in inventory_collisions(entries).items()},
            "prototype": prototype}


def identity_report(previous: dict, registry: dict, prototype: list[dict]) -> dict:
    baseline = previous["registry"]
    for kind in ("entries", "senses"):
        if any(registry[kind].get(anchor) != identity for anchor, identity in baseline[kind].items()):
            raise ValueError(f"Persistent {kind} must retain their original anchors and IDs")
    prior_notes = {note["SourceRow"]: note for note in previous["prototype"]}
    current_notes = {note["SourceRow"]: note for note in prototype}
    if set(prior_notes) != set(current_notes):
        raise ValueError("Prototype scope differs from the pinned review checkpoint")
    note_transitions = []
    for source, prior in sorted(prior_notes.items()):
        identifiers = tuple(prior[key] for key in ("entry_id", "sense_id", "anki_guid"))
        if identifiers != tuple(current_notes[source][key] for key in ("entry_id", "sense_id", "anki_guid")):
            raise ValueError(f"Prototype identity changed for {source}")
        note_transitions.append({"source_row": source, "entry_id": identifiers[0], "sense_id": identifiers[1],
                                 "anki_guid": identifiers[2], "status": "preserved"})
    moves = {ref: {"previous": old, "current": registry["source_bindings"].get(ref)}
             for ref, old in baseline["source_bindings"].items() if registry["source_bindings"].get(ref) != old}
    audited = {ref: {"entry_anchor": decision["to_entry"], "sense_anchor": decision["to_sense"]}
               for decision in registry.get("migrations", []) for ref in decision["sources"]}
    if any(ref not in audited or audited[ref] != change["current"] for ref, change in moves.items()):
        raise ValueError("Source binding changed without an active migration record")
    retired = registry.get("retired_senses", {})
    active_entries = {sense["entry_id"] for anchor, sense in registry["senses"].items() if anchor not in retired}
    retired_entries = {anchor: entry for anchor, entry in registry["entries"].items() if entry not in active_entries}
    return {"previous_handoff": previous["pin"], "previous_inventory_counts": previous["inventory_counts"],
            "unchanged_entry_ids": len(baseline["entries"]), "unchanged_sense_ids_and_guids": len(baseline["senses"]),
            "new_entries": {anchor: entry for anchor, entry in registry["entries"].items() if anchor not in baseline["entries"]},
            "new_senses": {anchor: sense for anchor, sense in registry["senses"].items() if anchor not in baseline["senses"]},
            "retired_entries": retired_entries,
            "retired_senses": {anchor: {"retired": registry["senses"][anchor], "active": registry["senses"][target]}
                               for anchor, target in retired.items()},
            "source_binding_changes": moves, "migrations": registry.get("migrations", []), "prototype": note_transitions}
