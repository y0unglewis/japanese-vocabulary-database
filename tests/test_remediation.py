import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from scripts.build_coverage import shareable_row
from scripts.coverage_metrics import input_index
from scripts.example_evidence import audit_examples, claimed_pair, verify_pair
from scripts.jmdict_candidates import dictionary_candidates
from scripts.licensed_coverage import audit_licensed_coverage
from scripts.package_audit import FILE_MANIFEST, member_manifest, verify_bundle
from scripts.support_inputs import verify_inputs
from scripts.vocabulary_rows import normalized_row


def fixture_word(source_id, level, record_id, *, form="例", reading="れい", examples=None):
    if source_id == "openjlpt":
        raw = {"id": record_id, "word": form, "reading": reading, "meanings": ["fixture"],
               "level": level, "examples": examples}
    else:
        raw = {"guid": record_id, "expression": form, "reading": reading, "meaning": "fixture"}
    return normalized_row(raw, {"source_id": source_id, "level": level, "row_number": record_id,
                                "path": "fixture", "admission_status": "staging" if source_id == "openjlpt" else "comparison-only"})


class RemediationTests(unittest.TestCase):
    def test_openjlpt_example_without_verified_pair_keeps_the_vocabulary(self):
        row = fixture_word("openjlpt", "N3", "1", examples=[{"ja": "例", "en": "example", "tatoeba_id": 17}])
        self.assertNotIn("license", row["examples"][0]["source"])
        entries, _ = audit_examples([row], Path("unused-fixture"), None, {})
        projected = shareable_row(row)
        self.assertIsNotNone(projected)
        self.assertIsNone(projected["examples"])
        self.assertEqual(projected["held_example_count"], 1)
        self.assertEqual(entries[0]["japanese_id"], 17)
        self.assertIsNone(entries[0]["english_id"])

    def test_sentence_match_requires_unique_bilingual_link_and_consistent_declared_id(self):
        example = {"ja": "例", "en": "example"}
        japanese = {1: {"id": 1, "text": "例"}}
        english = {2: {"id": 2, "text": "example"}, 3: {"id": 3, "text": "example"}}
        proof, reason = verify_pair(example, "openjlpt", (1, None, None), japanese, english, {1: {2, 3}})
        self.assertIsNone(proof)
        self.assertEqual(reason, "english_sentence_id_ambiguous")
        proof, _ = verify_pair(example, "bebop-extension", (1, 2, None), japanese, english, {1: {3}})
        self.assertIsNone(proof)
        claim = {"source": {"sourceId": "tatoeba", "japaneseId": "1", "englishId": "2",
                            "englishUrl": "https://tatoeba.org/sentences/show/3"}}
        self.assertEqual(claimed_pair(claim, "bebop-extension", {"tatoeba": {"license": "CC-BY-2.0-FR"}})[2],
                         "conflicting_or_invalid_sentence_pointer")

    def test_jmdict_lookup_honors_reading_restrictions_and_affix_evidence(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.xml.gz"
            data = '''<JMdict><entry><ent_seq>100</ent_seq><k_ele><keb>例</keb></k_ele>
            <k_ele><keb>別</keb></k_ele><r_ele><reb>れい</reb><re_restr>例</re_restr></r_ele>
            <sense><pos>suffix</pos></sense></entry></JMdict>'''
            path.write_bytes(gzip.compress(data.encode(), mtime=0))
            matches, scanned = dictionary_candidates(path, {("例", "れい"), ("別", "れい"), ("～例", "〜れい"), ("例", "れい〜")})
            self.assertEqual(scanned, 1)
            self.assertEqual(matches[("例", "れい")][0]["entry_id"], 100)
            self.assertEqual(matches[("～例", "〜れい")][0]["match_type"], "compatible_suffix_notation")
            self.assertNotIn(("別", "れい"), matches)
            self.assertNotIn(("例", "れい〜"), matches)

    def test_candidate_counts_distinguish_same_level_from_global_license_coverage(self):
        rows = [fixture_word("open-anki-jlpt", "N3", "1"), fixture_word("openjlpt", "N4", "2"),
                fixture_word("open-anki-jlpt", "N3", "3", form="本", reading="ほん")]
        report, queue = audit_licensed_coverage(input_index(rows), Path("unused-fixture"), None)
        self.assertEqual(report["by_level"][0]["comparison_only_source_pairs"], 2)
        self.assertEqual(report["unique_across_active_levels"]["comparison_only_source_pairs"], 1)
        self.assertEqual(report["unique_across_active_levels"]["candidate_pairs"], 2)
        self.assertIsNone(report["unique_across_active_levels"]["canonical_senses"])
        self.assertTrue(any(row["licensed_at_other_active_levels"] == ["N4"] for row in queue))
        self.assertTrue(all("expression" not in row and "reading" not in row for row in queue))

    def test_verify_pins_and_zip_member_hashes_detect_same_size_changes(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "snapshot"
            path.write_bytes(b"abc")
            pin = {"bytes": 3, "sha256": hashlib.sha256(b"abc").hexdigest()}
            sources = {"source": {"version": "fixture", "files": {"snapshot": pin}}}
            self.assertEqual(verify_inputs(root, sources)[0]["sha256"], pin["sha256"])
            path.write_bytes(b"abd")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                verify_inputs(root, sources)
            archive = root / "fixture.zip"
            manifest = json.dumps(member_manifest({"file.txt": b"abc"}))
            for text in ("abc", "abd"):
                with ZipFile(archive, "w") as output:
                    output.writestr("file.txt", text)
                    output.writestr(FILE_MANIFEST, manifest)
                if text == "abc":
                    self.assertEqual(verify_bundle(archive)["members"], 2)
                else:
                    with self.assertRaisesRegex(ValueError, "FILE_MANIFEST"):
                        verify_bundle(archive)


if __name__ == "__main__":
    unittest.main()
