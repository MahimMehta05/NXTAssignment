"""Unit tests for the Phase 2 assignment and tracker classes."""

import unittest
from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import patch

from main import TrackerMenu
from tracker import Assignment, AssignmentTracker, StudentStatus


class AssignmentTests(unittest.TestCase):
    def setUp(self):
        self.deadline = datetime(2026, 12, 10, 17)
        self.expiry = self.deadline + timedelta(days=1)
        self.assignment = Assignment("Loops", self.deadline, self.expiry, Decimal("25.5"))

    def test_constructor_initializes_assignment_details(self):
        self.assertEqual(self.assignment.title, "Loops")
        self.assertEqual(self.assignment.deadline, self.deadline)
        self.assertEqual(self.assignment.expires_at, self.expiry)
        self.assertEqual(self.assignment.max_marks, Decimal("25.5"))

    def test_status_at_deadline_and_expiry(self):
        minute = timedelta(minutes=1)
        cases = (
            (self.deadline - minute, self.expiry, "On Time"),
            (self.deadline, self.expiry, "On Time"),
            (self.deadline + minute, self.expiry + minute, "Late"),
            (None, self.expiry, "Pending"),
            (None, self.expiry + minute, "Expired"),
        )
        for submitted_at, now, expected in cases:
            with self.subTest(submitted_at=submitted_at, now=now):
                self.assertEqual(self.assignment.status_at(submitted_at, now), expected)

    def test_marks_are_finite_and_include_both_limits(self):
        for valid in ("0", "12.25", "25.5"):
            with self.subTest(valid=valid):
                self.assertTrue(self.assignment.accepts_marks(Decimal(valid)))
        for invalid in ("-0.01", "25.51", "NaN", "sNaN", "Infinity", "-Infinity"):
            with self.subTest(invalid=invalid):
                self.assertFalse(self.assignment.accepts_marks(Decimal(invalid)))


class TrackerTests(unittest.TestCase):
    def setUp(self):
        self.tracker = AssignmentTracker()
        self.expiry = datetime(2026, 12, 11, 17)
        self.sample = self.tracker.get_assignment("A01")

    def test_sample_data_and_report_rows(self):
        self.assertIsInstance(self.sample, Assignment)
        self.assertEqual(self.sample.title, "Python Basics")
        self.assertEqual(self.sample.deadline, datetime(2026, 12, 10, 17))
        self.assertEqual(self.sample.expires_at, self.expiry)
        self.assertEqual(self.sample.max_marks, Decimal("100"))

        rows = list(self.tracker.submission_statuses("A01", self.expiry))
        self.assertEqual(rows, [
            StudentStatus(
                "S01", "Aarav", "On Time", (datetime(2026, 12, 10, 16, 45),), None
            ),
            StudentStatus(
                "S02", "Diya", "On Time", (datetime(2026, 12, 10, 17),), None
            ),
            StudentStatus(
                "S03", "Ishaan", "Late", (datetime(2026, 12, 10, 17, 15),), None
            ),
            StudentStatus("S04", "Meera", "Pending", (), None),
            StudentStatus("S05", "Riya", "Pending", (), None),
        ])
    def test_retains_legacy_history_in_reverse_chronological_order(self):
        oldest = self.sample.deadline - timedelta(hours=1)
        newest = self.sample.deadline + timedelta(minutes=5)
        # Seed the history shape inherited from Phase 1.
        self.tracker._AssignmentTracker__submissions["A01", "S01"].extend([newest, oldest])
        self.tracker.grade_submission("A01", "S01", Decimal("0"))
        row = next(self.tracker.submission_statuses("A01", self.expiry))
        self.assertEqual(row.history, (newest, datetime(2026, 12, 10, 16, 45), oldest))
        self.assertEqual(row.status, "Late")
        self.assertEqual(row.marks, Decimal("0"))

    def test_post_assignment_preserves_original_constraints(self):
        valid = Assignment("", self.expiry, self.expiry, Decimal("0.25"))
        self.assertEqual(self.tracker.post_assignment("", valid), "Assignment posted.")
        self.assertIs(self.tracker.get_assignment(""), valid)
        self.assertEqual(
            self.tracker.post_assignment("A01", valid), "Assignment ID already exists."
        )
        early_expiry = Assignment(
            "Loops", self.expiry, self.expiry - timedelta(minutes=1), Decimal("10")
        )
        self.assertEqual(
            self.tracker.post_assignment("A02", early_expiry),
            "Expiry must be at or after the deadline.",
        )
        for marks in ("0", "-1", "NaN", "Infinity"):
            with self.subTest(marks=marks):
                assignment = Assignment("Loops", self.expiry, self.expiry, Decimal(marks))
                self.assertEqual(
                    self.tracker.post_assignment("A02", assignment),
                    "Maximum marks must be a positive, finite number.",
                )
        self.assertIsNone(self.tracker.get_assignment("A02"))

    def test_failed_operations_keep_existing_records(self):
        self.assertEqual(self.tracker.add_student("", "Neha"), "Student ID is required.")
        self.assertEqual(
            self.tracker.add_student("S06", ""), "Student name is required."
        )
        self.assertFalse(self.tracker.has_student("S06"))
        self.assertEqual(
            self.tracker.record_submission("S04", "A01", self.expiry + timedelta(minutes=1)),
            "Submission is after the assignment expiry.",
        )
        self.assertEqual(
            self.tracker.grade_submission("A01", "S04", Decimal("42")),
            "No submission to grade.",
        )
        self.assertEqual(
            self.tracker.record_submission("S04", "A01", self.expiry),
            "Submission recorded.",
        )
        self.assertEqual(
            self.tracker.record_submission("S04", "A01", self.sample.deadline),
            "Student has already submitted this assignment.",
        )
        self.assertEqual(
            self.tracker.grade_submission("A01", "S04", Decimal("42")), "Grade saved."
        )
        self.assertEqual(
            self.tracker.grade_submission("A01", "S04", Decimal("101")),
            "Marks obtained must be between 0 and 100.",
        )
        row = list(self.tracker.submission_statuses("A01", self.expiry))[3]
        self.assertEqual((row.status, row.history, row.marks), (
            "Late", (self.expiry,), Decimal("42")
        ))

    def test_menu_uses_injected_tracker_and_sessions_are_isolated(self):
        menu = TrackerMenu(self.tracker)
        with patch("builtins.input", side_effect=["S06", "Neha"]):
            with patch("builtins.print") as display:
                menu.add_student()
        display.assert_called_once_with("Student added.")
        self.assertTrue(self.tracker.has_student("S06"))
        other = AssignmentTracker()
        self.assertFalse(other.has_student("S06"))
        self.assertIsNot(other.get_assignment("A01"), self.sample)

    def test_internal_attributes_are_name_mangled(self):
        menu = TrackerMenu(self.tracker)
        for attr in ("__students", "__assignments", "__submissions", "__grades"):
            self.assertFalse(hasattr(self.tracker, attr))
        self.assertFalse(hasattr(menu, "__tracker"))


if __name__ == "__main__":
    unittest.main()