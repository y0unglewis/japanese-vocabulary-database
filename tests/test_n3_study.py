"""Study packages keep one auditable assignment per admitted sense."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.build_n3_study import DECK, plan_units, read_assignments


UNITS = [
    {"id": "irodori-01", "title": "Irodori 01", "kind": "textbook_lesson", "wordlist_pages": [3, 7]},
    {"id": "study-01", "title": "Self-study 01", "kind": "self_study"},
]


class StudyAssignmentTests(unittest.TestCase):
    def read(self, assignments, accepted):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "assignments.tsv"
            path.write_text("sense_id\tunit_id\twordlist_page\n" + assignments, encoding="utf-8")
            return read_assignments(path, UNITS, accepted)

    def test_accepts_one_assignment_per_admitted_sense(self):
        result = self.read("s1\tirodori-01\t3\ns2\tstudy-01\t-\n", {"s1", "s2"})
        self.assertEqual(result["s1"]["wordlist_page"], "3")
        self.assertEqual(result["s2"]["unit_id"], "study-01")

    def test_rejects_duplicate_missing_or_unadmitted_senses(self):
        for records in (
            "s1\tirodori-01\t3\ns1\tstudy-01\t-\n",
            "s1\tirodori-01\t3\n",
            "s1\tirodori-01\t3\ns2\tstudy-01\t-\ns3\tstudy-01\t-\n",
        ):
            with self.subTest(records=records), self.assertRaises(ValueError):
                self.read(records, {"s1", "s2"})

    def test_rejects_unsourced_chapter_and_textbook_claim_on_self_study(self):
        for records in (
            "s1\tirodori-01\t\ns2\tstudy-01\t-\n",
            "s1\tirodori-01\t8\ns2\tstudy-01\t-\n",
            "s1\tirodori-01\t3\ns2\tstudy-01\t3\n",
            "s1\tirodori-01\ns2\tstudy-01\t-\n",
        ):
            with self.subTest(records=records), self.assertRaises(ValueError):
                self.read(records, {"s1", "s2"})

    def test_chapter_order_precedes_priority_but_preserves_it_inside_a_unit(self):
        by_guid = {guid: {"sense_id": f"s{i}", "entry_id": f"e{i}"}
                   for i, guid in enumerate(("g1", "g2", "g3", "g4"), 1)}
        assignments = self.read("s1\tstudy-01\t-\ns2\tirodori-01\t6\ns3\tirodori-01\t5\ns4\tirodori-01\t4\n",
                                {"s1", "s2", "s3", "s4"})
        rows = [("g1", "Priority::P3"), ("g2", "Priority::P4"), ("g3", "Priority::P4"), ("g4", "JLPT::N3")]
        units, ordered = plan_units({"units": UNITS}, rows, by_guid, assignments)
        self.assertEqual([item["guid"] for item in ordered], ["g2", "g3", "g4", "g1"])
        self.assertEqual(units[0]["priority_counts"], {"P4": 2, "unknown": 1})
        self.assertEqual(units[0]["deck"], f"{DECK}::Unit 01 - Irodori 01")
        with self.assertRaises(ValueError):
            plan_units({"units": UNITS}, list(reversed(rows)), by_guid, assignments)
