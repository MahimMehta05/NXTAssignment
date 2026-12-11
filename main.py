"""Terminal interface for the assignment submission tracker."""

from datetime import datetime
from decimal import Decimal, InvalidOperation

from tracker import Assignment, AssignmentTracker


DATE_FORMAT = "%Y-%m-%d %H:%M"
DATE_PROMPT = "YYYY-MM-DD HH:MM"


class TrackerMenu:
    """Translate terminal input into tracker calls and display the results."""

    def __init__(self, tracker: AssignmentTracker):
        self.__tracker = tracker

    def add_student(self):
        student_id = input("Student ID: ").strip()
        error = self.__tracker.new_student_error(student_id)
        if error:
            print(error)
            return

        name = input("Student name: ").strip()
        print(self.__tracker.add_student(student_id, name))
    # Member 2 (Kritharth): Post assignment menu flow
    def post_assignment(self):
        assignment_id = input("Assignment ID: ").strip()
        error = self.__tracker.new_assignment_error(assignment_id)
        if error:
            print(error)
            return

        title = input("Title: ").strip()
        try:
            deadline = datetime.strptime(
                input(f"Deadline ({DATE_PROMPT}): "), DATE_FORMAT
            )
            expires_at = datetime.strptime(
                input(f"Expiry ({DATE_PROMPT}): "), DATE_FORMAT
            )
        except ValueError:
            print(f"Enter a valid date and time in {DATE_PROMPT} format.")
            return
        error = Assignment.expiry_error(deadline, expires_at)
        if error:
            print(error)
            return

        try:
            max_marks = Decimal(input("Maximum marks: ").strip())
        except InvalidOperation:
            print("Enter a number for maximum marks.")
            return

        assignment = Assignment(title, deadline, expires_at, max_marks)
        print(self.__tracker.post_assignment(assignment_id, assignment))
    # Member 3 (Mahim Mehta): Record submission menu flow
    def record_submission(self):
        student_id = input("Student ID: ").strip()
        if not self.__tracker.has_student(student_id):
            print("Student ID not found.")
            return

        assignment_id = input("Assignment ID: ").strip()
        error = self.__tracker.submission_error(student_id, assignment_id)
        if error:
            print(error)
            return

        try:
            submitted_at = datetime.strptime(
                input(f"Submission date and time ({DATE_PROMPT}): "), DATE_FORMAT
            )
        except ValueError:
            print(f"Enter a valid date and time in {DATE_PROMPT} format.")
            return

        print(self.__tracker.record_submission(student_id, assignment_id, submitted_at))   

    # Member 4 (Jayesh Choudhary): View status report menu flow
    def view_status(self):
        assignment_id = input("Assignment ID: ").strip()
        assignment = self.__tracker.get_assignment(assignment_id)
        if assignment is None:
            print("Assignment ID not found.")
            return

        now = datetime.now().replace(second=0, microsecond=0)
        print(f"\n{assignment_id} - {assignment.title}")
        print(f"Deadline: {assignment.deadline.strftime(DATE_FORMAT)}")
        print(f"Expires: {assignment.expires_at.strftime(DATE_FORMAT)}")
        print(f"Maximum marks: {assignment.max_marks}")
        for row in self.__tracker.submission_statuses(assignment_id, now):
            print(f"{row.student_id} - {row.name}: {row.status}")
            if row.history:
                print(f"  Latest submission: {row.history[0].strftime(DATE_FORMAT)}")
                if row.marks is None:
                    print("  Marks: Ungraded")
                else:
                    print(f"  Marks obtained: {row.marks} / {assignment.max_marks}")
            if len(row.history) > 1:
                print("  Previous submissions:")
                for submitted_at in row.history[1:]:
                    print(f"    {submitted_at.strftime(DATE_FORMAT)}")

    # Member 5 (Mandeep Singh): Grade submission menu flow
    def grade_submission(self):
        assignment_id = input("Assignment ID: ").strip()
        assignment = self.__tracker.get_assignment(assignment_id)
        if assignment is None:
            print("Assignment ID not found.")
            return

        student_id = input("Student ID: ").strip()
        error = self.__tracker.grading_error(assignment_id, student_id)
        if error:
            print(error)
            return

        try:
            marks = Decimal(
                input(f"Marks obtained (out of {assignment.max_marks}): ").strip()
            )
        except InvalidOperation:
            print("Enter a number for marks obtained.")
            return

        print(self.__tracker.grade_submission(assignment_id, student_id, marks))

    def run(self):
        print("Assignment Submission Tracker")
        while True:
            print(
                "\n1. Post Assignment\n2. Record Submission\n3. View Submission Status"
                "\n4. Exit\n5. Add Student\n6. Grade Submission"
            )
            choice = input("Choose an option: ").strip()
            if choice == "1":
                self.post_assignment()
            elif choice == "2":
                self.record_submission()
            elif choice == "3":
                self.view_status()
            elif choice == "4":
                break
            elif choice == "5":
                self.add_student()
            elif choice == "6":
                self.grade_submission()
            else:
                print("Enter a number from 1 to 6.")


def main():
    TrackerMenu(AssignmentTracker()).run()


if __name__ == "__main__":
    main()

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
