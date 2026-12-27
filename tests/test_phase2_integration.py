import bz2
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from scripts.build_coverage import build, read_json
from scripts.collect_bebop import ACTIVE_LEVELS, LEVELS, inspect_cached, parse_word_page, verify_robots


def digest(contents):
    return hashlib.sha256(contents).hexdigest()


def fixture_archives(raw_dir):
    sources = []
    for name, file_format, status in (("openjlpt", "json", "staging"),
                                       ("open-anki-jlpt", "csv", "comparison-only")):
        archive = raw_dir / f"{name}.zip"
        path_pattern = name + "/{level}." + file_format
        commit = "d" * 40
        with ZipFile(archive, "w") as snapshot:
            snapshot.comment = commit.encode()
            for level in LEVELS:
                expression, reading = ("語彙", "ごい") if level in {"N3", "N4"} else ("資料", "しりょう")
                if file_format == "json":
                    rows = json.dumps([{"id": level, "word": expression, "reading": reading,
                                        "meanings": ["fixture"], "level": level,
                                        "examples": [{"ja": "例", "en": "example", "tatoeba_id": 1},
                                                     {"ja": "例", "en": "uncleared", "tatoeba_id": 1}]}])
                else:
                    contents = io.StringIO(newline="")
                    writer = csv.writer(contents)
                    writer.writerow(["expression", "reading", "meaning", "tags", "guid"])
                    writer.writerow([expression, reading, "fixture", "fixture tag", level])
                    rows = contents.getvalue()
                snapshot.writestr(path_pattern.format(level=level.lower()), rows)
        sources.append({"id": name, "format": file_format, "archive": archive.name, "version": "fixture",
                        "status": status, "url": "https://example.org/fixture", "commit": commit,
                        "sha256": digest(archive.read_bytes()), "path_pattern": path_pattern,
                        "counts": {level.lower(): 1 for level in LEVELS}})
    return sources


def fixture_web_page(level):
    return f'''<a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="license">Fixture</a>
    <script type="application/ld+json">{{"@type":"DefinedTermSet",
    "url":"https://bebopjapanese.com/words/{level.lower()}","numberOfItems":1}}</script>
    <ul class="list"><li><a href="/words/example-{level.lower()}"><span class="l-word">例</span>
    <span class="l-reading">れい</span><span class="l-meaning">fixture</span></a></li></ul>'''.encode()


def fixture_bebop(raw_dir):
    cache = raw_dir / "bebop-web"
    cache.mkdir()
    (cache / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    (cache / "jlpt-word-list.html").write_text("The list is licensed CC BY-SA 4.0", encoding="utf-8")
    source = {"sourceId": "tatoeba", "japaneseId": "1", "englishId": "2",
              "japaneseUrl": "https://tatoeba.org/sentences/show/1",
              "englishUrl": "https://tatoeba.org/sentences/show/2",
              "attributionStatus": "complete-per-tatoeba-text-guidance"}
    notices = json.dumps({"sources": [{"id": "tatoeba", "license": "CC-BY-2.0-FR",
                                       "attribution": "Example attribution"}]}).encode()
    notices_pin = {"path": "notices.fixture.json", "sha256": digest(notices), "bytes": len(notices)}
    archive = raw_dir / "fixture.crx"
    archive.write_bytes(b"Cr24")
    packs = {}
    with ZipFile(archive, "a") as snapshot:
        for level in LEVELS:
            entry = {"id": level, "text": "例", "reading": "れい", "part": "noun", "meaning": "fixture",
                     "classification": {"level": level, "sourceId": "fixture", "sourceMeaning": "raw"},
                     "dictionary": {"entryId": "1000000", "sense": 1},
                     "examples": [{"japanese": "例", "english": "example", "source": source},
                                  {"japanese": "例", "english": "withheld", "source": None}]}
            raw = json.dumps({"schemaVersion": 1, "level": level, "version": "fixture", "entries": [entry]}).encode()
            pack_path = f"packs/{level.lower()}.json"
            packs[level] = {"level": level, "version": "fixture", "path": pack_path, "sha256": digest(raw),
                            "bytes": len(raw), "count": 1}
            snapshot.writestr("content/" + pack_path, raw)
            (cache / f"{level.lower()}.html").write_bytes(fixture_web_page(level))
        index = json.dumps({"schemaVersion": 1, "version": "fixture", "packs": list(packs.values()),
                            "notices": notices_pin}).encode()
        snapshot.writestr("content/collections.json", index)
        snapshot.writestr("content/" + notices_pin["path"], notices)
        snapshot.writestr("manifest.json", '{"version":"fixture"}')
    return archive, cache, {"id": "bebop-extension", "status": "staging", "version": "fixture",
                            "url": "https://example.org/fixture", "bytes": archive.stat().st_size,
                            "sha256": digest(archive.read_bytes()), "collections_sha256": digest(index),
                            "collections_version": "fixture", "packs": packs, "notices": notices_pin}


def fixture_verification_files(directory):
    directory.mkdir()
    tatoeba = {
        "jpn_sentences_detailed.tsv.bz2": "1\tjpn\t例\tJapanese fixture author\tfixture\tfixture\n",
        "eng_sentences_detailed.tsv.bz2": "2\teng\texample\tEnglish fixture author\tfixture\tfixture\n",
        "jpn_sentences_CC0.tsv.bz2": "",
        "eng_sentences_CC0.tsv.bz2": "2\teng\texample\tfixture\n",
        "jpn-eng_links.tsv.bz2": "1\t2\n",
    }
    pins = {}
    for name, values in tatoeba.items():
        contents = bz2.compress(values.encode())
        (directory / name).write_bytes(contents)
        pins[name] = {"bytes": len(contents), "sha256": digest(contents)}
    jmdict = gzip.compress('''<JMdict><entry><ent_seq>101</ent_seq><k_ele><keb>例</keb></k_ele>
    <r_ele><reb>れい</reb></r_ele></entry></JMdict>'''.encode(), mtime=0)
    (directory / "fixture.xml.gz").write_bytes(jmdict)
    return {"tatoeba": {"version": "fixture", "files": pins},
            "jmdict": {"version": "fixture", "archive": "fixture.xml.gz", "files": {
                "fixture.xml.gz": {"bytes": len(jmdict), "sha256": digest(jmdict)}
            }}}


class PipelineIntegrationTests(unittest.TestCase):
    def test_fixture_audit_reconciles_and_filters_for_sharing(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            archives = fixture_archives(root)
            extension, cache, pin = fixture_bebop(root)
            web_audit, _ = inspect_cached(cache)
            manifest = {"sources": archives, "bebop_extension": pin, "bebop_web": web_audit,
                        "verification_sources": fixture_verification_files(root / "support")}
            inventory = {"status": "word-level-observations-unavailable", "sources": [], "observations": []}
            public_out, local_out = root / "shareable", root / "local"
            public_out.mkdir()
            local_out.mkdir()
            public_summary = build(manifest, inventory, root, extension, cache, public_out, True)
            local_summary = build(manifest, inventory, root, extension, cache, local_out, False)
            self.assertEqual(public_summary["rows_reconciled"], 15)
            self.assertEqual(public_summary["row_dispositions"], {"staged": 8, "comparison-only": 4,
                                                                  "cross-level-comparison-only": 3})
            self.assertEqual(public_summary["coverage"], local_summary["coverage"])
            self.assertEqual(public_summary["bebop_distinct_new_keys_across_active_levels"], 1)
            self.assertEqual({file.stem.upper() for file in (public_out / "staging").iterdir()}, set(ACTIVE_LEVELS))
            public_rows = read_json(public_out / "staging" / "n3.json")
            self.assertEqual(len(public_rows), 2)
            self.assertTrue(all("raw" not in row for row in public_rows))
            self.assertTrue(all(row["exam_priority"] is None for row in public_rows))
            bebop = next(row for row in public_rows if row["provenance"]["source_id"] == "bebop-extension")
            self.assertEqual(bebop["source_example_count"], 2)
            self.assertEqual([example["en"] for example in bebop["examples"]], ["example"])
            self.assertEqual(bebop["held_example_count"], 1)
            self.assertNotIn("sourceMeaning", bebop["classification"])
            openjlpt = next(row for row in public_rows if row["provenance"]["source_id"] == "openjlpt")
            self.assertEqual([example["en"] for example in openjlpt["examples"]], ["example"])
            proof = openjlpt["examples"][0]["source"]
            self.assertEqual(proof["japanese"]["license"], "CC-BY-2.0-FR")
            self.assertEqual(proof["english"]["license"], "CC0-1.0")
            self.assertEqual(proof["english"]["id"], 2)
            self.assertEqual(openjlpt["held_example_count"], 1)
            self.assertEqual(public_summary["licensed_coverage"]["unique_across_active_levels"]["licensed_staging_pairs"], 3)
            self.assertEqual(len(read_json(local_out / "staging" / "n3.json")), 3)
            self.assertIsNone(read_json(public_out / "exam-evidence.json")["official_sample_token_total"])
            self.assertTrue(any(row["levels"] == ["N3", "N4"] for row in read_json(public_out / "level-conflicts.json")))

            pinned_web_page = cache / "n3.html"
            pinned_web_page.write_bytes(pinned_web_page.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "website cache differs"):
                build(manifest, inventory, root, extension, cache, root / "should-not-exist", True)

    def test_bebop_collection_checks_declared_counts_and_robots(self):
        html = fixture_web_page("N3")
        self.assertEqual(len(parse_word_page(html, "N3")), 1)
        with self.assertRaisesRegex(ValueError, "parsed 1, expected 2"):
            parse_word_page(html.replace(b'numberOfItems":1', b'numberOfItems":2'), "N3")
        with self.assertRaisesRegex(ValueError, "disallows"):
            verify_robots(b"User-agent: *\nDisallow: /words/\n")


if __name__ == "__main__":
    unittest.main()
