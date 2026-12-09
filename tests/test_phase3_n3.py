import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree

from scripts.n3_canonical import build_canonical
from scripts.n3_dictionary import matches_for_entry, verb_metadata
from scripts.n3_frequency import apply_frequency
from scripts.n3_identity import Registry
from scripts.n3_inputs import detached_annotation, pair_identifier
from scripts.n3_prototype import FIELDS, export_tsv
from scripts.n3_recovery import recover_pairs
from scripts.n3_semantics import screen_example, select_sense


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
                self.assertEqual(data[0], "unchanged-guid")
                self.assertNotIn("<example>", data[3])


if __name__ == "__main__":
    unittest.main()
