import copy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.build_n3_beta import export_update_tsv, verify_export, verify_resume
from scripts.n3_beta_enrichment import compile_new_card
from scripts.n3_beta_inputs import verify_recovery
from scripts.n3_beta_reports import compare_level_fronts, decision_for
from scripts.n3_prototype import review_digest


def fixture():
    source = {"row_id": "source:N3:1", "url": "https://example.org/word", "source_id": "openjlpt"}
    sense = {"sense_id": "sense", "entry_id": "entry", "anki_guid": "guid", "n3_evidence_status": "licensed_source",
             "priority": "P3", "frequency": {"rank": 42}, "verb_group": "ichidan", "transitivity": "transitive",
             "dictionary": {"entry_id": 123, "ordinal": 1, "pos": ["Ichidan verb", "transitive verb"]},
             "source_claims": [{"row_id": source["row_id"], "original_expression": "閉める", "original_reading": "しめる",
                                "disposition": "dictionary_sense_attached"}], "source_refs": [source]}
    draft = {"sense_id": "sense", "proof_row": source["row_id"], "dictionary": "123:1",
             "Expression": "閉める", "Reading": "しめる", "POS": "verb", "English": "to close",
             "Vietnamese": "đóng", "ExampleJA": "窓を閉めた。", "ExampleEN": "I closed the window.",
             "ExampleVI": "Tôi đã đóng cửa sổ.", "ContextCue": "Cửa sổ trong phòng.", "Usage": ""}
    return sense, draft, {source["row_id"]: {"level": "N3"}}


def review_for(draft):
    return {"sense_id": draft["sense_id"], "evidence_note": "The object 窓 and the inflection fit the transitive sense.",
            "content_sha256": review_digest(draft)}


class Phase4BetaTests(unittest.TestCase):
    def test_reviewed_card_preserves_identity_and_admitted_sense(self):
        sense, draft, staging = fixture()
        note = compile_new_card(draft, review_for(draft), sense, staging, "batch-01")
        self.assertEqual(note["anki_guid"], sense["anki_guid"])
        self.assertEqual(note["VerbGroup"], "ichidan")
        self.assertEqual(note["Transitivity"], "transitive")
        self.assertEqual(note["example_provenance"], "original_ai_authored")
        self.assertEqual(note["frequency"], sense["frequency"])
        self.assertFalse(note["review"]["human_reviewed"])

    def test_partial_or_unlicensed_source_does_not_export(self):
        sense, draft, staging = fixture()
        sense["source_claims"][0]["disposition"] = "dictionary_sense_provisional"
        with self.assertRaisesRegex(ValueError, "independently supported"):
            compile_new_card(draft, review_for(draft), sense, staging, "batch-01")
        self.assertEqual(decision_for(sense, {}, {})["status"], "held_partial_claims")
        sense["n3_evidence_status"] = "needs_n3_evidence"
        sense["recovery"] = [{"level_refs": [{"level": "N2"}, {"level": "N1"}]}]
        verdict = decision_for(sense, {}, {})
        self.assertEqual(verdict["status"], "held_n3_level")
        self.assertEqual(verdict["licensed_other_level_review"], ["N2"])

    def test_rejects_changed_review_hash_wrong_word_and_wrong_grammar(self):
        sense, draft, staging = fixture()
        with self.assertRaisesRegex(ValueError, "current semantic review"):
            compile_new_card({**draft, "ExampleVI": "Tôi sửa cửa sổ."}, review_for(draft), sense, staging, "batch-01")
        wrong_example = {**draft, "ExampleJA": "窓を開けた。"}
        with self.assertRaisesRegex(ValueError, "headword"):
            compile_new_card(wrong_example, review_for(wrong_example), sense, staging, "batch-01")
        changed_pos = {**draft, "POS": "noun"}
        with self.assertRaisesRegex(ValueError, "POS"):
            compile_new_card(changed_pos, review_for(changed_pos), sense, staging, "batch-01")

    def test_recovery_elsewhere_reconciles_source_level_and_pair(self):
        reference = {"row_id": "N2:1", "level": "N2", "source_id": "openjlpt"}
        recovery = [{"pair_id": "pair", "disposition": "licensed_elsewhere",
                      "approved_level_refs": [reference], "verified_pairs": [["例", "れい"]]}]
        stage = {"staging": {"N2": [{"row_id": "N2:1", "level": "N2", "comparison_key": ["例", "れい"],
                                     "provenance": {"source_id": "openjlpt"}}]},
                 "queue": [{"pair_id": "pair"}], "unresolved": []}
        verify_recovery(recovery, [], stage)
        wrong = copy.deepcopy(stage)
        wrong["staging"]["N2"][0]["comparison_key"] = ["外", "れい"]
        with self.assertRaisesRegex(ValueError, "invalid provenance"):
            verify_recovery(recovery, [], wrong)

    def test_cross_level_fronts_use_row_refs_and_n1_exact_only(self):
        summary = {"phase2": {"staging": {level: [] for level in ("N4", "N5", "N2")},
                              "conflicts": [{"method": "same_expression_and_reading", "key": ["例", "れい"],
                                             "row_refs": [{"row_id": "N1:1", "source_id": "open-anki-jlpt", "level": "N1"}]}]}}
        summary["phase2"]["staging"]["N4"].append({"row_id": "N4:1", "comparison_key": ["礼", "れい"],
                                                  "provenance": {"source_id": "openjlpt"}})
        report, = compare_level_fronts([{"sense_id": "sense", "Expression": "例", "Reading": "れい"}], summary)
        self.assertEqual([item["row_id"] for item in report["same_pair_estimates"]], ["N1:1"])
        self.assertEqual([item["row_id"] for item in report["same_reading_different_written"]], ["N4:1"])

    def test_resume_accepts_only_appending_to_exact_checkpoint(self):
        previous = {"version": "1", "input_sha256": "pin", "batches": [{"batch": "a", "sha256": "content"}]}
        verify_resume(previous, {**previous, "batches": [*previous["batches"], {"batch": "b"}]})
        with self.assertRaisesRegex(ValueError, "overwrite"):
            verify_resume(previous, {**previous, "batches": [{"batch": "a", "sha256": "edit"}]})
        with self.assertRaisesRegex(ValueError, "different canonical"):
            verify_resume(previous, {**previous, "input_sha256": "other"})

    def test_export_rejects_prototype_field_changes_and_duplicates(self):
        with TemporaryDirectory() as directory:
            prototype = Path(directory) / "original.tsv"
            current = Path(directory) / "beta.tsv"
            prototype.write_text("#guid column:1\nexisting\toriginal\n", encoding="utf-8")
            current.write_text("#guid column:1\nexisting\toriginal\nnew\tmore\n", encoding="utf-8")
            cards = [{"anki_guid": "existing"}, {"anki_guid": "new"}]
            verify_export(current, prototype, cards)
            current.write_text("#guid column:1\nexisting\tchanged\nnew\tmore\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "prototype"):
                verify_export(current, prototype, cards)

    def test_update_export_has_guid_content_and_no_mapped_tags(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "tagged.tsv"
            output = Path(directory) / "update.tsv"
            source.write_text("#guid column:1\n#tags column:3\n#columns:GUID\tWord\tTags\n"
                              "test-guid\t例\tPriority::P3\n", encoding="utf-8")
            export_update_tsv(source, output)
            self.assertEqual(output.read_text(encoding="utf-8"), "#guid column:1\n#columns:GUID\tWord\ntest-guid\t例\n")

if __name__ == "__main__":
    unittest.main()
