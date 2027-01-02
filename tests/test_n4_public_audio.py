"""Integrity and metadata checks for the public N4 v0.6.0 audio archives and records."""
import csv
import hashlib
import io
import json
import re
from pathlib import Path
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1] / "prototypes" / "n4-english"
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def checksum(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_manifest(data: bytes) -> dict[str, dict[str, str]]:
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8")), delimiter="\t"))
    if len(rows) != len({row["filename"] for row in rows}):
        raise ValueError("duplicate filename")
    if len(rows) != len({row["guid"] for row in rows}):
        raise ValueError("duplicate GUID")
    return {row["filename"]: row for row in rows}


def count_tsv_rows(path: Path) -> int:
    with path.open(encoding="utf-8", newline="") as f:
        return sum(1 for _ in csv.DictReader(f, delimiter="\t"))


class PublicN4AudioTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest_data = json.loads((ROOT / "ARTIFACTS.json").read_text(encoding="utf-8"))
        self.artifacts = self.manifest_data["public_archives"]

    def verify_archive(self, filename: str, manifest: str, folder: str) -> dict[str, dict[str, str]]:
        path = ROOT / "audio" / filename
        pin = self.artifacts[filename]
        self.assertEqual(path.stat().st_size, pin["bytes"])
        self.assertEqual(checksum(path.read_bytes()), pin["sha256"])
        with zipfile.ZipFile(path) as archive:
            self.assertIsNone(archive.testzip())
            credit = archive.read("CREDIT.txt").decode("utf-8")
            self.assertIn("VOICEVOX:四国めたん", credit)
            rows = parse_manifest(archive.read(manifest))
            self.assertEqual(len(rows), pin["clips"])
            self.assertCountEqual(
                archive.namelist(),
                [manifest, "CREDIT.txt", *[f"{folder}/{name}" for name in rows]],
            )
            for name, row in rows.items():
                self.assertEqual(row["status"], "ok")
                data = archive.read(f"{folder}/{name}")
                self.assertEqual(len(data), int(row["bytes"]))
                self.assertEqual(checksum(data), row["sha256"])
        return rows

    def test_artifacts_metadata(self) -> None:
        required_private = [
            "vocabulary.tsv",
            "audio_manifest.tsv",
            "sentence_manifest.tsv",
            "sentence_readings.tsv",
            "sentence_review_focus.tsv",
            "audio_qa.tsv",
            "kanji_hanviet.tsv",
            "reading_decisions.tsv",
            "overlap_n4_n5.tsv",
            "ocean-and-ember-jlpt-n4-v0.6.0.apkg",
            "ocean-and-ember-jlpt-n4-v0.5.0.apkg",
            "base/open-anki-jlpt-n4-deck-v0.3.0.apkg",
            "N4_FINAL_Ocean_Ember_N4_v0_6_0_Checkpoint.zip",
        ]
        for key in required_private:
            self.assertIn(key, self.manifest_data)
            entry = self.manifest_data[key]
            self.assertGreater(entry["bytes"], 0)
            self.assertRegex(entry["sha256"], HEX64)
        self.assertEqual(len(self.artifacts), 5)
        for name, entry in self.artifacts.items():
            self.assertGreater(entry["bytes"], 0)
            self.assertRegex(entry["sha256"], HEX64)
            self.assertGreater(entry["clips"], 0)
            self.assertTrue((ROOT / "audio" / name).is_file())

    def test_vocabulary_audio(self) -> None:
        manifest = "audio_manifest_public.tsv"
        rows = self.verify_archive("N4-v0.5.0-vocabulary-audio.zip", manifest, "audio")
        self.assertEqual(len(rows), 668)
        self.assertEqual(rows, parse_manifest((ROOT / manifest).read_bytes()))

    def test_sentence_audio(self) -> None:
        manifest = "sentence_manifest_public.tsv"
        combined: dict[str, dict[str, str]] = {}
        seen_guids: set[str] = set()
        for part in range(1, 5):
            rows = self.verify_archive(
                f"N4-v0.6.0-sentence-audio-part{part:02d}.zip",
                manifest,
                "audio_sentences",
            )
            self.assertEqual(len(rows), 167)
            self.assertFalse(combined.keys() & rows.keys())
            part_guids = {row["guid"] for row in rows.values()}
            self.assertFalse(seen_guids & part_guids)
            seen_guids.update(part_guids)
            combined.update(rows)
        self.assertEqual(len(combined), 668)
        self.assertEqual(len(seen_guids), 668)
        self.assertEqual(combined, parse_manifest((ROOT / manifest).read_bytes()))

    def test_word_sentence_and_lock_identity_alignment(self) -> None:
        words = parse_manifest((ROOT / "audio_manifest_public.tsv").read_bytes())
        sentences = parse_manifest((ROOT / "sentence_manifest_public.tsv").read_bytes())
        locks = json.loads((ROOT / "examples_lock.json").read_text(encoding="utf-8"))
        word_guids = {row["guid"] for row in words.values()}
        sent_guids = {row["guid"] for row in sentences.values()}
        self.assertEqual(word_guids, sent_guids)
        self.assertEqual(word_guids, set(locks.keys()))
        self.assertFalse(words.keys() & sentences.keys())
        self.assertEqual(len(words) + len(sentences), 1336)

    def test_config_templates_and_record_counts(self) -> None:
        cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["level"], "N4")
        self.assertEqual(cfg["version"], "0.6.0")
        self.assertEqual(cfg["notes"], 668)
        self.assertEqual(cfg["deck_id"], 2097673790)
        self.assertEqual(cfg["note_type_id"], 2000494194)

        for rel in ["templates/front.html", "templates/back.html", "templates/style.css", "templates/notetype.json"]:
            self.assertTrue((ROOT / rel).is_file(), f"missing {rel}")
        nt = json.loads((ROOT / "templates" / "notetype.json").read_text(encoding="utf-8"))
        self.assertEqual(nt["id"], 2000494194)
        self.assertEqual(nt["name"], "Ocean & Ember JLPT")

        locks = set(json.loads((ROOT / "examples_lock.json").read_text(encoding="utf-8")).keys())
        expected_counts = {
            "corrections.tsv": 57,
            "audio_overrides.tsv": 4,
            "sentence_overrides.tsv": 28,
            "review_queue.tsv": 6,
        }
        for filename, expected in expected_counts.items():
            path = ROOT / filename
            with path.open(encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f, delimiter="\t"))
            self.assertEqual(len(rows), expected, filename)
            self.assertTrue(all(row["guid"] in locks for row in rows), filename)
