import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from scripts.audit_sources import audit_source, ROOT


class SourceAuditTests(unittest.TestCase):
    def test_manifest(self):
        manifest = json.loads((ROOT / "sources/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["sources"]), 2)
        for source, status in zip(manifest["sources"], ("staging", "comparison-only"), strict=True):
            self.assertEqual(set(source["counts"]), {"n1", "n2", "n3", "n4", "n5"})
            self.assertEqual(len(source["sha256"]), 64)
            self.assertEqual(source["status"], status)
            self.assertEqual(len(source["commit"]), 40)

    def test_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / "fixture.zip"
            with zipfile.ZipFile(archive, "w") as snapshot:
                snapshot.writestr("n5.json", '[{"word":"test"}]')
            source = {"id": "fixture", "archive": archive.name,
                      "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                      "path_pattern": "{level}.json", "format": "json", "counts": {"n5": 1}}
            self.assertEqual(audit_source(source, root)["total"], 1)
            source["counts"]["n5"] = 2
            with self.assertRaises(ValueError):
                audit_source(source, root)
            source["sha256"] = "0" * 64
            with self.assertRaises(ValueError):
                audit_source(source, root)

    def test_schema_json(self):
        schema = json.loads((ROOT / "schemas/entry.schema.json").read_text(encoding="utf-8"))
        self.assertIn("senses", schema["required"])


if __name__ == "__main__":
    unittest.main()
