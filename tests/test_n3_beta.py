import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.build_n3_beta import export_update_tsv, verify_export, verify_resume
from scripts.n3_beta_enrichment import compile_new_card, verify_claim_review
from scripts.n3_beta_held import lexical_state, level_state
from scripts.n3_beta_inputs import read_predecessor, verify_recovery
from scripts.n3_beta_reports import compare_level_fronts, decision_for
from scripts.n3_beta_tags import TagSpec, additions
from scripts.n3_prototype import review_digest
from scripts.package_audit import write_verified_zip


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

    def test_reviewed_partial_claim_preserves_source_and_dictionary_identity(self):
        sense, draft, staging = fixture()
        proof, = sense["source_claims"]
        proof.update(disposition="dictionary_sense_provisional", candidate_dictionary_senses=[[123, 1]],
                     gloss_claims=[{"position": 1, "parts": [{"text": "to shut", "status": "unassigned"}]}])
        sense["dictionary"]["glosses"] = ["to close"]
        claim = {"sense_id": sense["sense_id"], "row_id": proof["row_id"], "claim_sha256": review_digest(proof),
                 "equivalences": [{"field": 1, "part": 1, "dictionary_gloss": "to close",
                                   "reason": "Shut is the action of closing the window."}]}
        original = copy.deepcopy(proof)
        note = compile_new_card(draft, review_for(draft), sense, staging, "batch-19", claim)
        self.assertEqual(note["anki_guid"], sense["anki_guid"])
        self.assertEqual(note["claim_review"], claim)
        self.assertEqual(proof, original)
        sense["source_claims"].append({"disposition": "dictionary_sense_attached", "row_id": "source:N3:2"})
        with self.assertRaisesRegex(ValueError, "without an attached claim"):
            compile_new_card(draft, review_for(draft), sense, staging, "batch-19", claim)

    def test_partial_claim_rejects_incomplete_conflicting_or_stale_evidence(self):
        fragments = [{"status": "unassigned"}, {"status": "unassigned"}]
        row = {"row_id": "N3:1", "disposition": "dictionary_sense_provisional", "candidate_dictionary_senses": [[123, 1]],
               "gloss_claims": [{"position": 1, "parts": fragments}]}
        dictionary = {"entry_id": 123, "ordinal": 1, "glosses": ["to close"]}
        supported = {"field": 1, "part": 1, "dictionary_gloss": "to close", "reason": "Closing is equivalent here."}
        claim = {"row_id": row["row_id"], "claim_sha256": review_digest(row),
                 "equivalences": [supported, {**supported, "part": 2}]}
        for changes in ({"claim_sha256": "stale"}, {"equivalences": [supported]},
                        {"equivalences": [supported, {**supported, "part": 2, "dictionary_gloss": "to open"}]}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                verify_claim_review(row, dictionary, {**claim, **changes})
        fragments[1]["status"] = "conflicting"
        with self.assertRaisesRegex(ValueError, "without conflicting evidence"):
            verify_claim_review(row, dictionary, {**claim, "claim_sha256": review_digest(row),
                                                "equivalences": [supported]})
        row["candidate_dictionary_senses"].append([123, 2])
        with self.assertRaisesRegex(ValueError, "one exact dictionary sense"):
            verify_claim_review(row, dictionary, {**claim, "claim_sha256": review_digest(row)})

    def test_held_audit_keeps_dictionary_candidates_separate_from_level_support(self):
        self.assertEqual(lexical_state(set(), set(), []), "no_compatible_dictionary_form")
        self.assertEqual(lexical_state({(1, 1), (1, 2)}, set(), []), "competing_dictionary_senses")
        self.assertEqual(lexical_state({(1, 1)}, {"existing"}, []), "requires_linkage_review_of_existing_identity")
        self.assertEqual(level_state([{"level": "N4"}]), "exact_form_licensed_at_other_level_only")
        self.assertEqual(level_state([{"level": "N3"}]), "exact_form_n3_row_requires_same_sense_support")
        self.assertEqual(level_state([]), "no_exact_form_in_licensed_level_lists")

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

    def test_review_can_admit_i_adjective_inflection_without_a_context_cue(self):
        sense, draft, staging = fixture()
        sense["dictionary"]["pos"] = ["adjective (keiyoushi)"]
        sense["source_claims"][0].update(original_expression="辛い", original_reading="からい")
        draft.update(Expression="辛い", Reading="からい", POS="i-adjective", English="spicy", Vietnamese="cay",
                     ExampleJA="そのカレーは辛かった。", ExampleEN="That curry was spicy.",
                     ExampleVI="Món cà ri đó cay.", ContextCue="")
        note = compile_new_card(draft, review_for(draft), sense, staging, "batch-03")
        self.assertEqual(note["ContextCue"], "")
        self.assertEqual(note["VerbGroup"], "")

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

    def test_resume_accepts_version_transition_only_from_pinned_beta(self):
        earlier = {"version": "0.2.0-beta.1", "input_sha256": "pin", "batches": [{"batch": "batch-01"}]}
        current = {**earlier, "version": "0.2.0-beta.2", "predecessor_beta": {"version": earlier["version"],
                   "sha256": "beta.1 digest"}, "batches": [*earlier["batches"], {"batch": "batch-02"}]}
        verify_resume(earlier, current)
        with self.assertRaisesRegex(ValueError, "version"):
            verify_resume({**earlier, "version": "0.1.1"}, current)
        with self.assertRaisesRegex(ValueError, "predecessor"):
            verify_resume({**current, "predecessor_beta": {"version": earlier["version"], "sha256": "other"}}, current)

    def test_predecessor_checks_zip_pin_and_exact_identity_registry(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "predecessor.zip"
            checkpoint = {"version": "0.2.0-beta.1", "input_sha256": "phase3"}
            archive = write_verified_zip({"reports/checkpoint.json": json.dumps(checkpoint).encode(),
                                          "summary.json": b'{"beta_notes": 1}',
                                          "canonical/identity-registry.json": b"registry bytes",
                                          "anki/Ocean_Ember_N3_Beta.tsv": b"pinned update"}, path)
            pin = {**archive, "filename": path.name, "version": checkpoint["version"], "commit": "approved"}
            baseline = {"registry_bytes": b"registry bytes", "bundle": {"sha256": "phase3"}}
            result = read_predecessor(path, pin, baseline)
            self.assertEqual((result["notes"], result["update_tsv"]), (1, b"pinned update"))
            with self.assertRaisesRegex(ValueError, "exact accepted"):
                read_predecessor(path, {**pin, "sha256": "untrusted"}, baseline)
            with self.assertRaisesRegex(ValueError, "registry differs"):
                read_predecessor(path, pin, {**baseline, "registry_bytes": b"untrusted"})

    def test_managed_tags_are_additive_and_priority_conflicts_use_casefold(self):
        spec = TagSpec("例", "れい", frozenset({"JLPT::N3", "Review::AIReviewed", "Priority::P3"}))
        tags = ["Personal::Vocabulary", "jlpt::n3"]
        self.assertEqual(additions(spec, tags), ({"Review::AIReviewed", "Priority::P3"}, False))
        self.assertEqual(additions(spec, tags + ["priority::p3"]), ({"Review::AIReviewed"}, False))
        self.assertEqual(additions(spec, tags + ["Priority::Personal"]), ({"Review::AIReviewed"}, True))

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
