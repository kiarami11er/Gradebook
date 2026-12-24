import unittest
import sqlite3
from gradebook import setup, save, records, summary, report


class GradeTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        setup(self.db)

    def test_demo(self):
        self.assertEqual(summary(records(self.db, "Demo Student")), (8, "3.50"))

    def test_empty(self):
        self.assertEqual(summary([]), (0, "N/A"))

    def test_weighting(self):
        self.assertEqual(summary([("Lab", 1, "A"), ("Math", 4, "B")]), (5, "3.20"))

    def test_failing_grade(self):
        self.assertEqual(summary([("Lab", 1, "F")]), (1, "0.00"))

    def test_update(self):
        save(self.db, "Demo Student", "Calculus I", "4", "A")
        self.assertEqual(summary(records(self.db, "Demo Student")), (8, "4.00"))

    def test_invalid(self):
        for values in [(" ", "1", "B"), ("Lab", "0", "A"), ("Lab", "1.5", "A"),
                       ("Lab", "31", "A"), ("Lab", "2", "E")]:
            with self.assertRaises(ValueError):
                save(self.db, "Demo Student", *values)

    def test_students(self):
        self.db.execute("INSERT INTO students VALUES ('Alex')")
        save(self.db, "Alex", "Programming I", "4", "C")
        self.assertEqual(records(self.db, "Alex"), [("Programming I", 4, "C")])
        self.assertEqual(summary(records(self.db, "Demo Student")), (8, "3.50"))

    def test_report(self):
        self.assertIn("GPA: 3.50", report("Demo Student", records(self.db, "Demo Student")))
