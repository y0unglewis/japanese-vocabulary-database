import unittest

from scripts.coverage_metrics import bebop_additions, candidate_reports, has_licensed_projection, input_index, row_audit
from scripts.vocabulary_rows import corroborate_website, fold_reading, normalized_row


def source_row(expression, reading, source="openjlpt", level="N3", number=1, identifier="identifier"):
    reference = {"source_id": source, "level": level, "row_number": number, "path": f"{level}.json",
                 "admission_status": "comparison-only" if source == "open-anki-jlpt" else "staging",
                 "website_urls": ["https://bebopjapanese.com/words/fixture"]}
    if source == "openjlpt":
        raw = {"id": identifier, "word": expression, "reading": reading, "meanings": ["fixture"], "level": level}
    elif source == "bebop-extension":
        raw = {"id": identifier, "text": expression, "reading": reading, "meaning": "fixture"}
    else:
        raw = {"guid": identifier, "expression": expression, "reading": reading, "meaning": "fixture"}
    return normalized_row(raw, reference)


class VocabularyRowTests(unittest.TestCase):
    def test_width_nfc_and_kana_folding_preserve_the_source(self):
        row = source_row("  ｶﾞｯｺｳ ", "カ\u3099ッコウ")
        self.assertEqual(row["expression"], "ガッコウ")
        self.assertEqual(row["reading"], "ガッコウ")
        self.assertEqual(row["comparison_key"], ("ガッコウ", "がっこう"))
        self.assertEqual(row["raw"]["word"], "  ｶﾞｯｺｳ ")
        self.assertEqual(fold_reading("コーヒー"), "こーひー")

    def test_original_identity_stays_stable_after_correction_or_reordering(self):
        old = source_row("開く", "ひらく")
        new = source_row("開く", "あく", number=10)
        self.assertEqual(old["source_record_id"], new["source_record_id"])
        self.assertNotEqual(old["row_id"], new["row_id"])
        self.assertIsNone(new["entry_id"])
        self.assertIsNone(new["anki_guid"])

    def test_distinct_readings_homophones_and_different_senses_are_retained(self):
        rows = [source_row("開く", "あく"), source_row("開く", "ひらく", number=2, identifier="reading"),
                source_row("空く", "あく", number=3, identifier="homophone"),
                source_row("開く", "あく", source="bebop-extension", identifier="match")]
        rows[0]["jmdict"] = {"entry_id": 101, "sense_index": 1}
        rows[-1]["jmdict"] = {"entry_id": 101, "sense_index": 2}
        index = input_index(rows)
        candidates, conflicts = candidate_reports(index)
        self.assertEqual(len(index["by_key"]), 3)
        self.assertEqual(len(candidates), 1)
        self.assertTrue(candidates[0]["different_dictionary_sense_indices"])
        self.assertEqual(candidates[0]["row_count"], 2)
        self.assertEqual(conflicts, [])

    def test_missing_reading_is_explicit(self):
        row = source_row("読む", "", source="open-anki-jlpt", level="N4")
        self.assertEqual(row["status"], "unresolved")
        self.assertIsNone(row["reading"])
        self.assertIsNone(row["comparison_key"])
        self.assertEqual(row["raw"]["reading"], "")
        self.assertEqual(row["reading_validation"]["status"], "unverified")

    def test_abnormal_and_unverified_readings_never_produce_match_keys(self):
        for raw, expected in (("頂く", "abnormal"), ("あく; ひらく", "unverified"), ("ー・", "abnormal")):
            with self.subTest(raw=raw):
                row = source_row("例", raw)
                self.assertEqual(row["reading_validation"]["status"], expected)
                self.assertEqual(row["status"], "unresolved")
                self.assertIsNone(row["comparison_key"])
                self.assertFalse(has_licensed_projection(row))
                self.assertEqual(row["raw"]["reading"], raw)

    def test_preserve_affix_and_phonetic_extension_notation(self):
        suffix = source_row("～円", "～えん")
        prefix = source_row("来", "らい～")
        extended = source_row("カㇰ", "カㇰ")
        self.assertEqual(suffix["reading_validation"]["kind"], "suffix_notation")
        self.assertEqual(suffix["comparison_key"], ("～円", "〜えん"))
        self.assertEqual(prefix["reading_validation"]["kind"], "prefix_notation")
        self.assertEqual(prefix["comparison_key"], ("来", "らい〜"))
        self.assertEqual(extended["reading_validation"]["status"], "valid")

    def test_staging_disposition_equals_projection_admission(self):
        staged = source_row("例", "れい", source="bebop-extension", identifier="staged")
        missing_web = source_row("例", "れい", source="bebop-extension", number=2, identifier="unconfirmed")
        missing_web["provenance"]["website_urls"] = []
        bad_admission = source_row("例", "れい", number=3)
        bad_admission["provenance"]["admission_status"] = "reference-only"
        comparison = source_row("例", "れい", source="open-anki-jlpt", number=4)
        deferred = source_row("例", "れい", level="N1")
        rows = [staged, missing_web, bad_admission, comparison, deferred]
        reconciliation, _ = row_audit(rows, input_index(rows))
        self.assertEqual([row["disposition"] for row in reconciliation], [
            "staged", "corroboration-pending", "admission-blocked", "comparison-only", "cross-level-comparison-only",
        ])
        self.assertEqual({row["row_id"] for row in rows if has_licensed_projection(row)},
                         {row["row_id"] for row in reconciliation if row["disposition"] == "staged"})

    def test_bebop_additions_consider_n1_and_surface_variant_candidates(self):
        n1 = source_row("読む", "よむ", level="N1")
        n3 = source_row("良い", "よい", identifier="alternate")
        n3["other_forms"] = ["よい"]
        rows = [n1, n3,
                source_row("読む", "よむ", source="bebop-extension", identifier="prior-level"),
                source_row("よい", "よい", source="bebop-extension", number=2, identifier="near"),
                source_row("新語", "しんご", source="bebop-extension", number=3, identifier="new")]
        index = input_index(rows)
        candidates, conflicts = candidate_reports(index)
        summaries, leads, total = bebop_additions(index, candidates)
        self.assertEqual(summaries[0]["absent_from_both_at_same_level"], 3)
        self.assertEqual(summaries[0]["absent_from_both_across_n5_to_n1"], 2)
        self.assertEqual(summaries[0]["possible_baseline_relations_among_candidates"], 1)
        self.assertEqual(total, 2)
        self.assertTrue(any(group["levels"] == ["N1", "N3"] for group in conflicts))
        self.assertEqual({row["expression"] for row in leads}, {"よい", "新語"})

    def test_web_corroboration_counts_kana_and_typography(self):
        pack = {"N3": [{"id": "example", "text": "ジャー", "reading": "じゃー", "meaning": "It's fine"}]}
        web = {"N3": [{"href": "/words/jaa", "word": "ジャー", "meaning": "it’s fine"}]}
        report, links = corroborate_website(pack, web)
        self.assertEqual(report["N3"]["matching_rows"], 1)
        self.assertEqual(links[("N3", "example")], ["https://bebopjapanese.com/words/jaa"])
        web["N3"][0]["meaning"] = "jar"
        report, links = corroborate_website(pack, web)
        self.assertEqual(report["N3"]["web_only_rows"], 1)
        self.assertEqual(links, {})


if __name__ == "__main__":
    unittest.main()
