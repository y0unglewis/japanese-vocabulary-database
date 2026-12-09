import unittest

from scripts.exam_evidence import attach_exam_evidence, priority_for


def observation(**overrides):
    base = {"kind": "official_sample", "match_status": "verified", "level": "N3",
            "document_id": None, "token_count": None, "distinct_document_count": None}
    return {**base, **overrides}


class ExamEvidenceTests(unittest.TestCase):
    def test_aggregate_tokens_or_unsourced_document_counts_support_at_most_p2(self):
        self.assertEqual(priority_for("N3", [observation(token_count=30)]), "P2")
        self.assertEqual(priority_for("N3", [observation(distinct_document_count=5)]), "P2")
        self.assertIsNone(priority_for("N3", [observation()]))
        self.assertIsNone(priority_for("N3", [observation(document_id="sample", token_count=0)]))

    def test_p1_requires_distinct_canonical_documents_at_relevant_levels(self):
        sample = observation(document_id="same-sample", token_count=7)
        different = observation(document_id="different-sample", level="N4")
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


if __name__ == "__main__":
    unittest.main()
