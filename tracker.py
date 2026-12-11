"""In-memory records and business rules for the assignment tracker."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Iterator, Optional, Tuple


@dataclass(frozen=True)
class Assignment:
    """Assignment details and rules that depend on its dates or maximum marks."""

    title: str
    deadline: datetime
    expires_at: datetime
    max_marks: Decimal

    @staticmethod
    def expiry_error(deadline: datetime, expires_at: datetime) -> Optional[str]:
        if expires_at < deadline:
            return "Expiry must be at or after the deadline."
        return None

    def status_at(self, submitted_at: Optional[datetime], now: datetime) -> str:
        if submitted_at is None:
            return "Expired" if now > self.expires_at else "Pending"
        return "On Time" if submitted_at <= self.deadline else "Late"

    def accepts_marks(self, marks: Decimal) -> bool:
        return marks.is_finite() and 0 <= marks <= self.max_marks


@dataclass(frozen=True)
class StudentStatus:
    """One student's submission and grade details for an assignment report."""

    student_id: str
    name: str
    status: str
    history: Tuple[datetime, ...]
    marks: Optional[Decimal]


class AssignmentTracker:
    """Own the records for one session and apply the existing project rules."""

    def __init__(self):
        self.__students = {
            "S01": "Aarav",
            "S02": "Diya",
            "S03": "Ishaan",
            "S04": "Meera",
            "S05": "Riya",
        }
        self.__assignments = {
            "A01": Assignment(
                "Python Basics",
                datetime(2026, 12, 10, 17, 0),
                datetime(2026, 12, 11, 17, 0),
                Decimal("100"),
            ),
        }
        self.__submissions = {
            ("A01", "S01"): [datetime(2026, 12, 10, 16, 45)],
            ("A01", "S02"): [datetime(2026, 12, 10, 17, 0)],
            ("A01", "S03"): [datetime(2026, 12, 10, 17, 15)],
        }
        self.__grades = {}

    def has_student(self, student_id: str) -> bool:
        return student_id in self.__students

    def new_student_error(self, student_id: str) -> Optional[str]:
        if not student_id:
            return "Student ID is required."
        if self.has_student(student_id):
            return "Student ID already exists."
        return None

    def add_student(self, student_id: str, name: str) -> str:
        error = self.new_student_error(student_id)
        if error:
            return error
        if not name:
            return "Student name is required."

        self.__students[student_id] = name
        return "Student added."

    def get_assignment(self, assignment_id: str) -> Optional[Assignment]:
        return self.__assignments.get(assignment_id)

    def new_assignment_error(self, assignment_id: str) -> Optional[str]:
        if assignment_id in self.__assignments:
            return "Assignment ID already exists."
        return None

    def post_assignment(self, assignment_id: str, assignment: Assignment) -> str:
        error = self.new_assignment_error(assignment_id) or assignment.expiry_error(
            assignment.deadline, assignment.expires_at
        )
        if error:
            return error
        if not assignment.max_marks.is_finite() or assignment.max_marks <= 0:
            return "Maximum marks must be a positive, finite number."

        self.__assignments[assignment_id] = assignment
        return "Assignment posted."

    def submission_error(self, student_id: str, assignment_id: str) -> Optional[str]:
        if not self.has_student(student_id):
            return "Student ID not found."
        if assignment_id not in self.__assignments:
            return "Assignment ID not found."
        if (assignment_id, student_id) in self.__submissions:
            return "Student has already submitted this assignment."
        return None

    def record_submission(
        self, student_id: str, assignment_id: str, submitted_at: datetime
    ) -> str:
        error = self.submission_error(student_id, assignment_id)
        if error:
            return error
        if submitted_at > self.__assignments[assignment_id].expires_at:
            return "Submission is after the assignment expiry."

        self.__submissions[assignment_id, student_id] = [submitted_at]
        return "Submission recorded."

    def grading_error(self, assignment_id: str, student_id: str) -> Optional[str]:
        if assignment_id not in self.__assignments:
            return "Assignment ID not found."
        if not self.has_student(student_id):
            return "Student ID not found."
        if (assignment_id, student_id) not in self.__submissions:
            return "No submission to grade."
        return None

    def grade_submission(
        self, assignment_id: str, student_id: str, marks: Decimal
    ) -> str:
        error = self.grading_error(assignment_id, student_id)
        if error:
            return error
        assignment = self.__assignments[assignment_id]
        if not assignment.accepts_marks(marks):
            return f"Marks obtained must be between 0 and {assignment.max_marks}."

        self.__grades[assignment_id, student_id] = marks
        return "Grade saved."

    def submission_statuses(
        self, assignment_id: str, now: datetime
    ) -> Iterator[StudentStatus]:
        """Yield student rows in roster order for a known assignment."""
        assignment = self.__assignments[assignment_id]
        for student_id, name in self.__students.items():
            key = (assignment_id, student_id)
            history = tuple(sorted(self.__submissions.get(key, []), reverse=True))
            latest = history[0] if history else None
            yield StudentStatus(
                student_id, name, assignment.status_at(latest, now),
                history, self.__grades.get(key),
            )
