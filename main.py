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

# -View Status
def view_status():
    assignment_id = input("Assignment ID: ").strip()
    if assignment_id not in assignments:
        print("Assignment ID not found.")
        return

    assignment = assignments[assignment_id]
    deadline = assignment["deadline"]
    expires_at = assignment["expires_at"]
    max_marks = assignment["max_marks"]
    now = datetime.now().replace(second=0, microsecond=0)
    print(f"\n{assignment_id} - {assignment['title']}")
    print(f"Deadline: {deadline.strftime(DATE_FORMAT)}")
    print(f"Expires: {expires_at.strftime(DATE_FORMAT)}")
    print(f"Maximum marks: {max_marks}")
    for student_id, name in students.items():
        key = (assignment_id, student_id)
        history = sorted(submissions.get(key, []), reverse=True)
        latest = history[0] if history else None
        status = get_status(latest, deadline)
        if latest is None and now > expires_at:
            status = "Expired"
        print(f"{student_id} - {name}: {status}")
        if latest is not None:
            print(f"  Latest submission: {latest.strftime(DATE_FORMAT)}")
            if key in grades:
                print(f"  Marks obtained: {grades[key]} / {max_marks}")
            else:
                print("  Marks: Ungraded")
        if len(history) > 1:
            print("  Previous submissions:")
            for submitted_at in history[1:]:
                print(f"    {submitted_at.strftime(DATE_FORMAT)}")

# Assignment creation
def post_assignment():
    assignment_id = input("Assignment ID: ").strip()
    if assignment_id in assignments:
        print("Assignment ID already exists.")
        return

    title = input("Title: ").strip()
    try:
        deadline = datetime.strptime(input(f"Deadline ({DATE_PROMPT}): "), DATE_FORMAT)
        expires_at = datetime.strptime(input(f"Expiry ({DATE_PROMPT}): "), DATE_FORMAT)
    except ValueError:
        print(f"Enter a valid date and time in {DATE_PROMPT} format.")
        return
    if expires_at < deadline:
        print("Expiry must be at or after the deadline.")
        return

    try:
        max_marks = Decimal(input("Maximum marks: ").strip())
    except InvalidOperation:
        print("Enter a number for maximum marks.")
        return
    if not max_marks.is_finite() or max_marks <= 0:
        print("Maximum marks must be a positive, finite number.")
        return

    assignments[assignment_id] = {
        "title": title,
        "deadline": deadline,
        "expires_at": expires_at,
        "max_marks": max_marks,
    }
    print("Assignment posted.")

# Submission recording
def record_submission():
    student_id = input("Student ID: ").strip()
    if student_id not in students:
        print("Student ID not found.")
        return

    assignment_id = input("Assignment ID: ").strip()
    if assignment_id not in assignments:
        print("Assignment ID not found.")
        return

    key = (assignment_id, student_id)
    if key in submissions:
        print("Student has already submitted this assignment.")
        return

    try:
        submitted_at = datetime.strptime(
            input(f"Submission date and time ({DATE_PROMPT}): "), DATE_FORMAT
        )
    except ValueError:
        print(f"Enter a valid date and time in {DATE_PROMPT} format.")
        return
    if submitted_at > assignments[assignment_id]["expires_at"]:
        print("Submission is after the assignment expiry.")
        return

    submissions[key] = [submitted_at]
    print("Submission recorded.")

def grade_submission():
    assignment_id = input("Assignment ID: ").strip()
    if assignment_id not in assignments:
        print("Assignment ID not found.")
        return

    student_id = input("Student ID: ").strip()
    if student_id not in students:
        print("Student ID not found.")
        return

    key = (assignment_id, student_id)
    if key not in submissions:
        print("No submission to grade.")
        return

    max_marks = assignments[assignment_id]["max_marks"]
    try:
        marks = Decimal(input(f"Marks obtained (out of {max_marks}): ").strip())
    except InvalidOperation:
        print("Enter a number for marks obtained.")
        return
    if not marks.is_finite() or not 0 <= marks <= max_marks:
        print(f"Marks obtained must be between 0 and {max_marks}.")
        return

    grades[key] = marks
    print("Grade saved.")


# Status calculation
def get_status(submitted_at, deadline):
    if submitted_at is None:
        return "Pending"
    if submitted_at <= deadline:
        return "On Time"
    return "Late"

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
