import unittest

from scripts.exam_evidence import attach_exam_evidence, bucket_exam_metrics, priority_for


def observation(**overrides):
    base = {"kind": "official_sample", "match_status": "verified", "level": "N3",
            "document_id": None, "token_count": None, "distinct_document_count": None,
            "source_id": "publisher", "scope": "sample collection"}
    return {**base, **overrides}


class ExamEvidenceTests(unittest.TestCase):
    def test_aggregate_tokens_or_unsourced_document_counts_support_at_most_p2(self):
        self.assertEqual(priority_for("N3", [observation(token_count=30)]), "P2")
        self.assertEqual(priority_for("N3", [observation(distinct_document_count=5)]), "P2")
        self.assertIsNone(priority_for("N3", [observation()]))
        self.assertIsNone(priority_for("N3", [observation(document_id="known-document-link")]))
        self.assertIsNone(priority_for("N3", [observation(document_id="sample", token_count=0)]))

    def test_p1_requires_distinct_canonical_documents_at_relevant_levels(self):
        sample = observation(document_id="same-sample", token_count=7)
        different = observation(document_id="different-sample", level="N4", occurrence="present")
        self.assertEqual(priority_for("N3", [sample, sample]), "P2")
        self.assertEqual(priority_for("N3", [sample, different]), "P1")
        self.assertEqual(priority_for("N4", [sample, different]), "P2")

    def test_community_and_ambiguous_evidence_cannot_promote_exam_priority(self):
        unverified = observation(kind="community_unverified", document_id="claimed", token_count=4)
        ambiguous = observation(match_status="ambiguous", document_id="sample", token_count=9)
        self.assertIsNone(priority_for("N3", [unverified, ambiguous]))
        corpus = observation(kind="corpus", supports_core=True)
        self.assertEqual(priority_for("N3", [unverified, ambiguous, corpus]), "P3")
        self.assertEqual(priority_for("N3", [], ranking_ready=True), "P4")

    def test_attach_requires_approved_source_and_canonical_document(self):
        item = {**observation(document_id="sample", token_count=3), "source_id": "official",
                "target": {"source_id": "openjlpt", "original_id": "word", "level": "N3"},
                "match_method": "reading and sense checked", "scope": "fixture"}
        row = {"provenance": {"source_id": "openjlpt", "original_id": "word"},
               "level": "N3", "status": "valid", "exam_evidence": None, "exam_priority": None}
        source = {"id": "official", "kind": "official_sample", "status": "reference-only",
                  "documents": {"sample": "N3"}, "url": "https://example.org/fixture", "attribution": "fixture"}
        inventory = {"observations": [item, item], "sources": [source], "ranking_ready": False}
        with self.assertRaisesRegex(ValueError, "Unapproved evidence source"):
            attach_exam_evidence([row], inventory)
        source["status"] = "approved-metadata"
        self.assertEqual(attach_exam_evidence([row], inventory), 1)
        self.assertEqual(row["exam_priority"], "P2")
        self.assertIsNone(row["exam_evidence"][0]["distinct_document_count"])

    def test_unmeasured_buckets_and_incomplete_zero_remain_unknown(self):
        positive = {"row_id": "positive", "comparison_key": ("例", "れい"),
                    "exam_evidence": [observation(token_count=4)]}
        negative = {"row_id": "negative", "comparison_key": ("本", "ほん"),
                    "exam_evidence": [observation(token_count=0)]}
        unmeasured = {"row_id": "unmeasured", "comparison_key": ("物", "もの"), "exam_evidence": None}
        attested, metrics = bucket_exam_metrics([positive], "N3")
        self.assertEqual(attested, 1)
        self.assertIsNone(metrics["official_sample"]["confirmed_positive_document_count"])
        self.assertIsNone(metrics["official_exam"]["attested_pairs_in_observations"])
        self.assertIsNone(bucket_exam_metrics([unmeasured], "N3")[0])
        incomplete_sample = bucket_exam_metrics([negative, unmeasured], "N3")[1]["official_sample"]
        self.assertIsNone(incomplete_sample["attested_pairs_in_observations"])
        self.assertEqual(incomplete_sample["scopes"][0]["token_counts_by_row"], {"negative": [0]})
        self.assertEqual(incomplete_sample["scopes"][0]["distinct_document_counts_by_row"], {})
        explicit_zero = bucket_exam_metrics([negative], "N3")[1]["official_sample"]
        self.assertEqual(explicit_zero["attested_pairs_in_observations"], 0)
        self.assertEqual(explicit_zero["status"], "verified_zero")

    def test_document_identity_and_token_counts_remain_separate_across_mirrors(self):
        matches = [observation(document_id="sample", token_count=5),
                   observation(source_id="mirror", document_id="sample", token_count=5)]
        row = {"row_id": "1", "comparison_key": ("例", "れい"), "exam_evidence": matches}
        report = bucket_exam_metrics([row], "N3")[1]["official_sample"]
        self.assertEqual(report["confirmed_positive_document_count"], 1)
        self.assertEqual(report["attested_pairs_in_observations"], 1)
        self.assertEqual(priority_for("N3", matches), "P2")
        self.assertEqual([scope["token_counts_by_row"] for scope in report["scopes"]], [{"1": [5]}, {"1": [5]}])


if __name__ == "__main__":
    unittest.main()
