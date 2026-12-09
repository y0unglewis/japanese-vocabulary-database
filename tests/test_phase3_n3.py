import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree

from scripts.n3_canonical import build_canonical
from scripts.n3_collisions import inventory_collisions, prototype_fronts
from scripts.n3_dictionary import matches_for_entry, verb_metadata
from scripts.n3_frequency import apply_frequency
from scripts.n3_identity import Registry
from scripts.n3_inputs import detached_annotation, pair_identifier
from scripts.n3_prototype import FIELDS, export_tsv, review_digest, reviewed_metadata
from scripts.n3_recovery import recover_pairs
from scripts.n3_semantics import adjudicate_glosses, screen_example, select_sense
from scripts.n3_transitions import identity_report


def match(entry_id=123, ordinal=1, glosses=("to finish",)):
    return {"entry_id": entry_id, "ordinal": ordinal, "glosses": glosses,
            "pos": ("Ichidan verb", "transitive verb"), "form_basis": "written"}


def fixture_row(source_ref, expression="済ませる", reading="すませる", glosses=None):
    return {"row_id": f"fixture:N3:{source_ref}", "source_record_id": source_ref,
            "expression": expression, "reading": reading, "comparison_key": [expression, reading],
            "en_glosses": glosses or ["to finish"], "jmdict": {"entry_id": 123, "sense_index": None},
            "pos": ["v1", "vt"], "other_forms": None, "other_readings": None, "examples": None,
            "provenance": {"source_id": "openjlpt", "url": "https://example.org/source"},
            "level": "N3", "classification": None}


class Phase3Tests(unittest.TestCase):
    def test_partial_overlap_keeps_order_original_qualifiers_and_conflicting_glosses(self):
        row = fixture_row("claims", glosses=["to finish, to depart; to fill (a box, crate)", "to rest"])
        selected, competing = match(glosses=("to finish", "to fill (a box)")), match(entry_id=456, glosses=("to depart",))
        self.assertEqual(select_sense(row, [selected, competing])[0], selected)
        claims, candidates = adjudicate_glosses(row, [selected, competing], selected, None)
        self.assertEqual(candidates, [[123, 1], [456, 1]])
        self.assertEqual([claim["original"] for claim in claims], row["en_glosses"])
        self.assertEqual([part["status"] for claim in claims for part in claim["parts"]],
                         ["matched", "conflicting", "unassigned", "unassigned"])
        self.assertEqual(claims[0]["parts"][2]["text"], "to fill (a box, crate)")
        handoff = {"staging": {"N3": [row]}, "conflicts": [], "counts": {"rights_verified_examples": 0}}
        entries, _, dispositions, _, _ = build_canonical(
            handoff, {("済ませる", "すませる"): [selected, competing]}, [], {}, "pinned", {}, None)
        self.assertEqual(dispositions[0]["disposition"], "dictionary_sense_provisional")
        self.assertEqual(entries[0]["senses"][0]["source_claims"][0]["gloss_claims"], claims)

    def test_unresolved_homographs_retain_independent_source_claims(self):
        rows = [fixture_row(f"claim-{index}") for index in range(2)]
        for row in rows:
            row["jmdict"] = None
        handoff = {"staging": {"N3": rows}, "conflicts": [], "counts": {"rights_verified_examples": 0}}
        entries, _, dispositions, _, _ = build_canonical(handoff, {("済ませる", "すませる"): [match(), match(entry_id=456)]},
                                                         [], {}, "pinned", {}, None)
        self.assertEqual(len(entries), 2)
        self.assertEqual(len({item["sense_id"] for item in dispositions}), 2)
        for entry in entries:
            sense, = entry["senses"]
            claim, = sense["source_claims"]
            self.assertIsNone(sense["dictionary"])
            self.assertEqual(claim["candidate_dictionary_senses"], [[123, 1], [456, 1]])
            self.assertEqual(claim["gloss_claims"][0]["parts"][0]["status"], "unassigned")

    def test_dictionary_respects_orthographic_reading_and_sense_restrictions(self):
        entry = ElementTree.fromstring('''<entry><ent_seq>123</ent_seq>
        <k_ele><keb>済ませる</keb></k_ele><k_ele><keb>済らせる</keb></k_ele>
        <r_ele><reb>すませる</reb><re_restr>済ませる</re_restr></r_ele>
        <r_ele><reb>すまらせる</reb><re_restr>済らせる</re_restr></r_ele>
        <sense><stagk>済ませる</stagk><stagr>すませる</stagr><pos>Ichidan verb</pos><pos>transitive verb</pos>
        <gloss>finish something</gloss></sense><sense><stagk>済らせる</stagk><gloss>second sense</gloss></sense></entry>''')
        pairs = {("済ませる", "すませる"), ("済らせる", "すませる"), ("済らせる", "すまらせる")}
        results = list(matches_for_entry(entry, {pair: [(pair, "exact")] for pair in pairs}))
        self.assertEqual([(pair, item["ordinal"]) for pair, item in results],
                         [(('済ませる', 'すませる'), 1), (('済らせる', 'すまらせる'), 2)])
        self.assertEqual(verb_metadata(results[0][1]["pos"]), ("ichidan", "transitive"))

    def test_shared_dictionary_id_and_shared_gloss_do_not_resolve_ambiguity(self):
        row = fixture_row("original")
        senses = [match(ordinal=1), match(ordinal=2, glosses=("to finish", "to be over"))]
        self.assertEqual(select_sense(row, senses), (None, "ambiguous_dictionary_senses"))
        self.assertEqual(select_sense(row, [match(glosses=("to be finished",))])[0], None)
        corrected = {"expected_glosses": ["to finish"], "sense": [123, 2]}
        self.assertEqual(select_sense(row, senses, corrected)[0]["ordinal"], 2)

    def test_semantic_screen_still_holds_licensed_polysense_examples(self):
        row = fixture_row("original")
        sense = {"en_glosses": ["to finish"], "verb_group": "ichidan", "dictionary": match()}
        example = {"ja": "手続きを済ませた。", "en": "I finished the paperwork.", "license_status": "verified"}
        self.assertEqual(screen_example(example, row, sense, [match()])[0], "alignment_candidate")
        self.assertEqual(screen_example(example, row, sense, [match(ordinal=2)])[0], "held")
        self.assertEqual(screen_example({**example, "ja": "帰った。"}, row, sense, [match()])[0], "held")

    def test_registry_alias_preserves_all_existing_identities(self):
        registry = Registry()
        entry, sense = registry.assign("old-entry", "old-sense", ["record-1"])
        registry.data["entry_aliases"]["new-entry-label"] = "old-entry"
        registry.data["sense_aliases"]["new-sense-label"] = "old-sense"
        resumed = Registry(registry.data)
        self.assertEqual(resumed.assign("new-entry-label", "new-sense-label", ["record-1"]), (entry, sense))
        with self.assertRaisesRegex(ValueError, "Explicit identity migration"):
            resumed.assign("other-entry", "other-sense", ["record-1"])

    def test_reviewed_merge_keeps_survivor_and_retired_guids_and_blocks_implicit_rebinding(self):
        registry = Registry()
        _, old = registry.assign("source:record", "source:record:source-sense", ["record"])
        _, target = registry.assign("jmdict:123", "jmdict:123:old:1", ["attested"])
        decision = {"id": "review-01", "kind": "merge", "from_sense": "source:record:source-sense",
                    "to_entry": "jmdict:123", "to_sense": "jmdict:123:old:1", "sources": ["record"],
                    "reviewer": "fixture reviewer", "evidence": "Same spelling, reading, restrictions and reviewed meaning."}
        target_anchor = decision["to_sense"]
        with self.assertRaisesRegex(ValueError, "Explicit identity migration"):
            registry.assign("jmdict:123", target_anchor, ["record"])
        with self.assertRaisesRegex(ValueError, "conflicts with the registered source bindings"):
            registry.migrate({**decision, "sources": ["attested"]})
        self.assertNotIn("migrations", registry.data)
        registry.migrate(decision)
        self.assertEqual(registry.assign("jmdict:123", target_anchor, ["record"])[1], target)
        self.assertEqual(registry.data["senses"][decision["from_sense"]], old)
        self.assertIn("pending_owner_approval", registry.data["migrations"][0]["collection_policy"])
        with self.assertRaisesRegex(ValueError, "Retired sense"):
            registry.assign("source:record", decision["from_sense"], [])

    def test_reviewed_split_keeps_old_guid_and_allocates_only_new_sense(self):
        registry = Registry()
        _, prior = registry.assign("source:record", "source:record:source-sense", ["record", "another"])
        decision = {"id": "review-02", "kind": "split", "from_sense": "source:record:source-sense",
                    "to_entry": "source:another", "to_sense": "source:another:source-sense", "sources": ["another"],
                    "reviewer": "fixture reviewer", "evidence": "Context establishes a separate lexical sense."}
        with self.assertRaisesRegex(ValueError, "proper subset"):
            registry.migrate({**decision, "sources": ["record", "another"]})
        registry.migrate(decision)
        self.assertEqual(registry.assign("source:record", decision["from_sense"], ["record"])[1], prior)
        new = registry.assign(*registry.source_anchors("another"), ["another"])[1]
        self.assertNotEqual(prior["anki_guid"], new["anki_guid"])
        self.assertNotIn("retired_senses", registry.data)

    def test_canonical_rebuild_reports_a_reviewed_provisional_to_dictionary_migration(self):
        provisional = fixture_row("legacy", glosses=["complete the task"])
        attested = fixture_row("attested")
        handoff = {"staging": {"N3": [provisional, attested]}, "conflicts": [], "counts": {"rights_verified_examples": 0}}
        dictionary = {("済ませる", "すませる"): [match()]}
        _, previous, _, _, _ = build_canonical(handoff, dictionary, [], {}, "pinned", {}, None)
        correction = {provisional["row_id"]: {"sense": [123, 1], "expected_glosses": provisional["en_glosses"],
                                              "reason": "The source usage describes finishing a task."}}
        with self.assertRaisesRegex(ValueError, "Explicit identity migration"):
            build_canonical(handoff, dictionary, [], correction, "pinned", {}, previous)
        registry = Registry(previous)
        registry.migrate({"id": "confirmed-provisional", "kind": "merge",
                          "from_sense": "source:legacy:source-sense", "to_entry": "jmdict:123",
                          "to_sense": "jmdict:123:pinned:1", "sources": ["legacy"],
                          "reviewer": "fixture reviewer", "evidence": "Verified equivalent uses of finishing a task."})
        entries, migrated, _, _, _ = build_canonical(handoff, dictionary, [], correction, "pinned", {}, registry.data)
        self.assertEqual(len(entries), 1)
        report = identity_report({"registry": previous, "prototype": [], "pin": {}, "inventory_counts": {}}, migrated, [])
        retired = report["retired_senses"]["source:legacy:source-sense"]
        self.assertEqual(retired["active"], previous["senses"]["jmdict:123:pinned:1"])
        self.assertEqual(retired["retired"], previous["senses"]["source:legacy:source-sense"])
        self.assertEqual(list(report["source_binding_changes"]), ["legacy"])

    def test_global_registry_reuses_recovery_and_edition_aliases_in_next_level(self):
        old = Registry()
        recovered = old.source_anchors("level-independent-source", recovery=True)
        _, prior = old.assign(*recovered, [])
        _, lexical = old.assign("jmdict:123", "jmdict:123:edition-a:1", ["n3-source"])
        old.data["sense_aliases"]["jmdict:123:edition-b:4"] = "jmdict:123:edition-a:1"
        later = Registry(old.data)
        self.assertEqual(later.assign(*later.source_anchors("level-independent-source"), ["level-independent-source"])[1], prior)
        self.assertEqual(later.assign("jmdict:123", "jmdict:123:edition-b:4", ["n4-source"])[1], lexical)

    def test_build_distinguishes_attested_senses_from_unresolved_source_claims(self):
        first = fixture_row("reference-a")
        duplicate = fixture_row("reference-b")
        unresolved = fixture_row("reference-c", glosses=["to be finished"])
        handoff = {"staging": {"N3": [first, duplicate, unresolved]}, "conflicts": [],
                   "counts": {"rights_verified_examples": 0}}
        evidence = {("済ませる", "すませる"): [match()]}
        entries, registry, dispositions, _, _ = build_canonical(handoff, evidence, [], {}, "pinned", {}, None)
        self.assertEqual(len(entries), 2)
        self.assertEqual(sum(item["disposition"] == "source_sense_pending" for item in dispositions), 1)
        handoff["staging"]["N3"].reverse()
        replay = build_canonical(handoff, evidence, [], {}, "pinned", {}, registry)
        self.assertEqual(replay[0], entries)
        self.assertEqual(replay[1], registry)

    def test_lexical_recovery_preserves_unverified_n3_level(self):
        pair = ("例", "れい")
        locator = "open-anki-jlpt:N3:1"
        comparison = {locator: {"key": pair}}
        handoff = {"staging": {"N3": []}, "queue": [{"pair_id": pair_identifier(pair),
            "row_refs": [{"row_id": locator}], "jmdict_candidates": [{"entry_id": 123}]}], "unresolved": []}
        reports, _, records = recover_pairs(handoff, comparison, {pair: [match()]}, True)
        self.assertEqual(reports[0]["disposition"], "recovered_lexical_evidence")
        self.assertEqual(reports[0]["approved_level_refs"], [])
        self.assertEqual(records[0]["comparison_row_ids"], [locator])
        self.assertEqual(recover_pairs(handoff, comparison, {pair: [match(), match(entry_id=456)]}, True)[0][0]["disposition"], "held")
        self.assertEqual(detached_annotation({"form": "しまった (かん)", "kana": "しまった (かん)"}), ("しまった", "しまった"))
        self.assertIsNone(detached_annotation({"form": "しまった (別)", "kana": "しまった (かん)"}))

    def test_frequency_keeps_unmeasured_and_shared_surface_unknown(self):
        def sense(identifier, form, reading, status="licensed_source"):
            return {"entry_id": identifier, "n3_evidence_status": status,
                    "forms": [{"expression": form, "reading": reading, "n3_evidence_status": status}]}

        senses = [sense("a", "生", "せい"), sense("b", "生", "なま"), sense("c", "本", "ほん"),
                  sense("d", "例", "れい", "needs_n3_evidence"), sense("e", "例語", "れいご")]
        apply_frequency(senses, {form: {"surface": form, "rank": rank, "zipf": level} for form, rank, level in
                                 (("生", 2, 5.0), ("本", 7, 4.0), ("例", 72, 3.7))})
        self.assertEqual([entry["priority"] for entry in senses], [None, None, "P3", None, None])
        self.assertIsNone(senses[0]["frequency"])
        self.assertIsNone(senses[-1]["frequency"])

    def test_anki_tsv_guid_is_separate_from_field_updates(self):
        card = {field: "" for field in FIELDS}
        card.update(Expression="例", Reading="れい", anki_guid="unchanged-guid", priority=None)
        with TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.tsv"
            for gloss in ("example", "revised <example>"):
                card["English"] = gloss
                export_tsv(path, [card])
                lines = path.read_text(encoding="utf-8").splitlines()
                data, = list(csv.reader([line for line in lines if not line.startswith("#")], delimiter="\t"))
                self.assertIn("#guid column:1", lines)
                self.assertNotIn("KanaOptIn", lines[6])
                self.assertNotIn("LegacyKanaKeep", lines[6])
                self.assertNotIn("ListeningOptIn", lines[6])
                self.assertEqual(data[0], "unchanged-guid")
                self.assertNotIn("<example>", data[3])

    def test_inventory_distinguishes_forms_reading_keys_and_recovery_status(self):
        def form(expression, reading, licensed=True):
            return {"expression": expression, "reading": reading, "reading_key": reading,
                    "n3_evidence_status": "licensed_source" if licensed else "needs_n3_evidence"}

        entries = [{"senses": [{"sense_id": "one", "forms": [form("下ろす", "おろす"), form("あいにく", "あいにく")]},
                               {"sense_id": "two", "forms": [form("降ろす", "おろす"), form("下ろす", "おろす", False)]}]}]
        result = inventory_collisions(entries)
        self.assertEqual(result["ambiguous_expressions"], [])
        self.assertEqual(result["ambiguous_expression_reading_pairs"], [])
        self.assertEqual(result["ambiguous_readings"], [{"key": "おろす", "sense_ids": ["one", "two"]}])
        self.assertEqual(result["identical_faces"], [{"key": ["あいにく", "あいにく"], "sense_ids": ["one"]}])

    def test_front_collisions_require_distinguishing_cues_and_suppress_kana_only(self):
        def card(expression, reading, guid, cue=""):
            return {"Expression": expression, "Reading": reading, "anki_guid": guid, "ContextCue": cue}

        first = card("下ろす", "おろす", "one", "A box on a shelf")
        second = card("降ろす", "おろす", "two")
        with self.assertRaisesRegex(ValueError, "Indistinguishable kana"):
            prototype_fronts([first, second])
        with self.assertRaisesRegex(ValueError, "Indistinguishable kanji"):
            prototype_fronts([first, card("下ろす", "おろす", "other", "a  box on a shelf")])
        second["ContextCue"] = "Passengers and a taxi"
        report = prototype_fronts([first, second, card("わざわざ", "わざわざ", "kana")])
        self.assertEqual(report["redundant_kana_suppressed"], ["kana"])
        self.assertEqual(report["remaining_indistinguishable_fronts"], 0)
        self.assertEqual([row["front"] for row in report["surface_groups_requiring_cues"]["kana"]], ["おろす"])
        with self.assertRaisesRegex(ValueError, "Indistinguishable mixed_visual"):
            prototype_fronts([card("ある", "あり", "one", "Identical context"),
                              card("有る", "ある", "two", "Identical context")])

    def test_prototype_requires_reviewed_content_and_explicit_restricted_valency(self):
        positions = ("noun (common)", "noun or participle which takes the aux. verb suru", "transitive verb", "intransitive verb")
        sense = {"dictionary": {**match(), "pos": positions}, "verb_group": "irregular", "transitivity": "both"}
        card = {"SourceRow": "one", "POS": "noun, suru-verb", "VerbGroup": "irregular", "Transitivity": "transitive",
                "ExampleJA": "説明を誤解した。"}
        review = {"Entry": "123", "Sense": "1", "ContentSHA256": review_digest(card),
                  "MetadataScope": "example_construction", "ReviewNote": "The illustration teaches a direct object."}
        self.assertEqual(reviewed_metadata(card, sense, review)["canonical_transitivity"], "both")
        with self.assertRaisesRegex(ValueError, "hash|no longer applies"):
            reviewed_metadata({**card, "ExampleJA": "別の文。"}, sense, review)
        with self.assertRaisesRegex(ValueError, "verb metadata"):
            reviewed_metadata(card, sense, {**review, "MetadataScope": "dictionary_sense"})


if __name__ == "__main__":
    unittest.main()
