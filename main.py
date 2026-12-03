from datetime import datetime
from decimal import Decimal, InvalidOperation
import time


DATE_FORMAT = "%Y-%m-%d %H:%M"
DATE_PROMPT = "YYYY-MM-DD HH:MM"

# Sample data and report display
students = {
    "S01": "Aarav",
    "S02": "Diya",
    "S03": "Ishaan",
    "S04": "Meera",
    "S05": "Riya",
}

assignments = {
    "A01": {
        "title": "Python Basics",
        "deadline": datetime(2026, 12, 10, 17, 0),
        "expires_at": datetime(2026, 12, 11, 17, 0),
        "max_marks": Decimal("100"),
    },
}

submissions = {
    ("A01", "S01"): [datetime(2026, 12, 10, 16, 45)],
    ("A01", "S02"): [datetime(2026, 12, 10, 17, 0)],
    ("A01", "S03"): [datetime(2026, 12, 10, 17, 15)],
}

grades = {}


def add_student():
    student_id = input("Student ID: ").strip()
    if not student_id:
        print("Student ID is required.")
        return
    if student_id in students:
        print("Student ID already exists.")
        return

    name = input("Student name: ").strip()
    if not name:
        print("Student name is required.")
        return

    students[student_id] = name
    print("Student added.")


# Menu and program flow
def main():
    print("Assignment Submission Tracker")
    while True:
        print(
            "\n1. Post Assignment\n2. Record Submission\n3. View Submission Status"
            "\n4. Exit\n5. Add Student\n6. Grade Submission"
        )
        choice = input("Choose an option: ").strip()
        if choice == "1":
            post_assignment()
        elif choice == "2":
            record_submission()
        elif choice == "3":
            view_status()
        elif choice == "4":
            break
        elif choice == "5":
            add_student()
        elif choice == "6":
            grade_submission()
        else:
            print("Enter a number from 1 to 6.")


if __name__ == "__main__":
    main()
