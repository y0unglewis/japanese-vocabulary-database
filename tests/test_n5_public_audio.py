"""Integrity checks for the owner-approved, source-minimized N5 v0.6.0 audio archives."""
import csv
import hashlib
import io
import json
from pathlib import Path
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1] / "prototypes" / "n5-english"

def checksum(data):
    return hashlib.sha256(data).hexdigest()

def parse_manifest(data):
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8")), delimiter="\t"))
    if len(rows) != len({row["filename"] for row in rows}):
        raise ValueError("duplicate filename")
    if len(rows) != len({row["guid"] for row in rows}):
        raise ValueError("duplicate GUID")
    return {row["filename"]: row for row in rows}

class PublicN5AudioTests(unittest.TestCase):
    def setUp(self):
        self.artifacts = json.loads((ROOT / "ARTIFACTS.json").read_text(encoding="utf-8"))["public_archives"]

    def verify_archive(self, filename, manifest, folder):
        path = ROOT / "audio" / filename
        pin = self.artifacts[filename]
        self.assertEqual(path.stat().st_size, pin["bytes"])
        self.assertEqual(checksum(path.read_bytes()), pin["sha256"])
        with zipfile.ZipFile(path) as archive:
            self.assertIsNone(archive.testzip())
            self.assertIn("VOICEVOX:四国めたん", archive.read("CREDIT.txt").decode("utf-8"))
            rows = parse_manifest(archive.read(manifest))
            self.assertEqual(len(rows), pin["clips"])
            self.assertCountEqual(archive.namelist(), [manifest, "CREDIT.txt", *[folder + "/" + name for name in rows]])
            for name, row in rows.items():
                self.assertEqual(row["status"], "ok")
                data = archive.read(folder + "/" + name)
                self.assertEqual(len(data), int(row["bytes"]))
                self.assertEqual(checksum(data), row["sha256"])
        return rows

    def test_vocabulary_audio(self):
        manifest = "audio_manifest_public.tsv"
        rows = self.verify_archive("N5-v0.5.0-vocabulary-audio.zip", manifest, "audio")
        self.assertEqual(len(rows), 718)
        self.assertEqual(rows, parse_manifest((ROOT / manifest).read_bytes()))

    def test_sentence_audio(self):
        manifest = "sentence_manifest_public.tsv"
        combined = {}
        for part in range(1, 5):
            rows = self.verify_archive(f"N5-v0.6.0-sentence-audio-part{part:02d}.zip", manifest, "audio_sentences")
            self.assertFalse(combined.keys() & rows.keys())
            combined.update(rows)
        self.assertEqual(len(combined), 718)
        self.assertEqual(len({row["guid"] for row in combined.values()}), 718)
        self.assertEqual(combined, parse_manifest((ROOT / manifest).read_bytes()))

    def test_word_sentence_identity_alignment(self):
        words = parse_manifest((ROOT / "audio_manifest_public.tsv").read_bytes())
        sentences = parse_manifest((ROOT / "sentence_manifest_public.tsv").read_bytes())
        self.assertEqual({row["guid"] for row in words.values()}, {row["guid"] for row in sentences.values()})
        self.assertFalse(words.keys() & sentences.keys())
        self.assertEqual(len(words) + len(sentences), 1436)
