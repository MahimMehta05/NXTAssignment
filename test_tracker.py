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