<h1 align="center">Assignment Submission Tracker</h1>

<p align="center">
  A command-line program that tracks assignment submissions for a class.
</p>

<p align="center">
  <img alt="Python 3" src="https://img.shields.io/badge/python-3-3776AB?logo=python&logoColor=white">
  <img alt="No dependencies" src="https://img.shields.io/badge/dependencies-none-2ea44f">
</p>

## Start

```bash
python3 main.py
```

The program needs Python 3. It has no other requirements.

## Menu

| Option | Action |
| --- | --- |
| 1. Post Assignment | Add an assignment with a deadline, an expiry time, and maximum marks. |
| 2. Record Submission | Save the submission time of a student. |
| 3. View Submission Status | Show the status of each student for one assignment. |
| 4. Exit | Stop the program. |
| 5. Add Student | Add a student ID and a name. |
| 6. Grade Submission | Save the marks of a submitted assignment. |

## Status

| Status | Meaning |
| --- | --- |
| On Time | The student submitted at or before the deadline. |
| Late | The student submitted after the deadline. |
| Pending | The student did not submit yet. |
| Expired | The student did not submit and the expiry time has passed. |

## Rules

- Enter dates as `YYYY-MM-DD HH:MM`.
- Each student can submit each assignment one time.
- The program rejects a submission that is after the expiry time.
- Marks must be from 0 to the maximum marks.
- The program keeps data in memory only. Data is lost when the program stops.

## Sample data

The program starts with students `S01` to `S05` and assignment `A01` (Python Basics).
