import io
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import main


class MenuTests(unittest.TestCase):
    # Member 1 (Afanul): Terminal harness, menu flow, restart, and add-student tests
    def run_terminal(self, *inputs):
        result = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("main.py"))],
            input="\n".join(inputs) + "\n",
            text=True,
            capture_output=True,
            check=True,
            timeout=10,
        )
        self.assertEqual(result.stderr, "")
        return result.stdout

    def run_menu(self, *inputs):
        output = io.StringIO()
        with patch("builtins.input", side_effect=(*inputs, "4")) as read_input:
            with redirect_stdout(output):
                main.main()
        self.assertEqual(read_input.call_count, len(inputs) + 1)
        return output.getvalue()

    def test_all_menu_options_and_repeated_operations_in_terminal(self):
        output = self.run_terminal(
            "0",
            "3", "A01",
            "5", " S06 ", " Neha ",
            "1", "A02", "Loops", "2026-12-10 17:00", "2026-12-11 17:00", "25.5",
            "2", "S06", "A02", "2026-12-11 17:00",
            "2", "S06", "A02",
            "6", "A02", "S06", "0",
            "3", "A02",
            "6", "A02", "S06", "25.5",
            "3", "A02",
            "4",
        )
        for line in (
            "1. Post Assignment",
            "2. Record Submission",
            "3. View Submission Status",
            "4. Exit",
            "5. Add Student",
            "6. Grade Submission",
            "Enter a number from 1 to 6.",
            "A01 - Python Basics",
            "S01 - Aarav: On Time",
            "S02 - Diya: On Time",
            "S03 - Ishaan: Late",
            "Student added.",
            "Assignment posted.",
            "Submission recorded.",
            "Student has already submitted this assignment.",
            "Latest submission: 2026-12-11 17:00",
        ):
            with self.subTest(line=line):
                self.assertIn(line, output)
        self.assertEqual(output.count("Grade saved."), 2)
        self.assertEqual(output.count("S06 - Neha: Late"), 2)
        self.assertIn("Marks obtained: 0 / 25.5", output)
        self.assertIn("Marks obtained: 25.5 / 25.5", output)

    def test_terminal_restart_restores_sample_data(self):
        first_run = self.run_terminal(
            "5", "S06", "Neha",
            "1", "A02", "Loops", "2026-12-10 17:00", "2026-12-11 17:00", "25.5",
            "2", "S04", "A01", "2026-12-10 17:00",
            "6", "A01", "S01", "75",
            "3", "A01",
            "4",
        )
        self.assertIn("S04 - Meera: On Time", first_run)
        self.assertIn("Marks obtained: 75 / 100", first_run)
        self.assertIn("S06 - Neha:", first_run)

        restarted = self.run_terminal("3", "A02", "3", "A01", "4")
        self.assertIn("Assignment ID not found.", restarted)
        self.assertNotIn("S06 - Neha:", restarted)
        self.assertNotIn("Marks obtained: 75 / 100", restarted)
        self.assertIn(
            "S01 - Aarav: On Time\n"
            "  Latest submission: 2026-12-10 16:45\n"
            "  Marks: Ungraded",
            restarted,
        )
        self.assertRegex(restarted, r"S04 - Meera: (Pending|Expired)")

    def test_add_student_keeps_existing_validation(self):
        cases = [
            (("5", " "), "Student ID is required."),
            (("5", " S01 "), "Student ID already exists."),
            (("5", "S06", " "), "Student name is required."),
        ]
        for inputs, message in cases:
            with self.subTest(inputs=inputs):
                self.assertIn(message, self.run_menu(*inputs))

    # Member 2 (Kritharth): Post assignment terminal validation tests
    def test_post_assignment_keeps_existing_validation(self):
        prefix = ("1", "A02", "Loops")
        deadline = "2026-12-10 17:00"
        dates = (*prefix, deadline, "2026-12-11 17:00")
        date_message = "Enter a valid date and time in YYYY-MM-DD HH:MM format."
        cases = [
            (("1", "A01"), "Assignment ID already exists."),
            ((*prefix, "invalid"), date_message),
            ((*prefix, deadline, "invalid"), date_message),
            ((*prefix, deadline, "2026-12-10 16:59"),
             "Expiry must be at or after the deadline."),
            ((*dates, "invalid"), "Enter a number for maximum marks."),
            ((*dates, "0"), "Maximum marks must be a positive, finite number."),
            ((*dates, "NaN"), "Maximum marks must be a positive, finite number."),
        ]
        for inputs, message in cases:
            with self.subTest(inputs=inputs):
                self.assertIn(message, self.run_menu(*inputs))

    # Member 3 (Mahim Mehta): Record submission terminal validation tests
    def test_record_submission_keeps_existing_validation(self):
        cases = [
            (("2", "S99"), "Student ID not found."),
            (("2", "S04", "A99"), "Assignment ID not found."),
            (("2", "S01", "A01"), "Student has already submitted this assignment."),
            (("2", "S04", "A01", "invalid"),
             "Enter a valid date and time in YYYY-MM-DD HH:MM format."),
            (("2", "S04", "A01", "2026-12-11 17:01"),
             "Submission is after the assignment expiry."),
        ]
        for inputs, message in cases:
            with self.subTest(inputs=inputs):
                self.assertIn(message, self.run_menu(*inputs))

    # Member 5 (Mandeep Singh): Grade submission terminal validation tests
    def test_grade_submission_keeps_existing_validation(self):
        cases = [
            (("6", "A99"), "Assignment ID not found."),
            (("6", "A01", "S99"), "Student ID not found."),
            (("6", "A01", "S04"), "No submission to grade."),
            (("6", "A01", "S01", "invalid"), "Enter a number for marks obtained."),
            (("6", "A01", "S01", "-1"), "Marks obtained must be between 0 and 100."),
            (("6", "A01", "S01", "100.01"), "Marks obtained must be between 0 and 100."),
            (("6", "A01", "S01", "Infinity"), "Marks obtained must be between 0 and 100."),
        ]
        for inputs, message in cases:
            with self.subTest(inputs=inputs):
                self.assertIn(message, self.run_menu(*inputs))

    # Member 4 (Jayesh Choudhary): View status terminal validation test
    def test_view_status_with_unknown_assignment(self):
        self.assertIn("Assignment ID not found.", self.run_menu("3", "A99"))


if __name__ == "__main__":
    unittest.main()
