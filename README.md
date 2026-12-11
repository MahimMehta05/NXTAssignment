# Assignment Submission Tracker

Command-line Python app for **PES University · UQ26CA651A (Section C, Project 1)** to post assignments, record student submissions, grade them, and view status reports.

- **Phase 1 & Phase 2 complete** (`tracker.py`, `main.py`, `test_tracker.py`, `test_menu.py`); Phase 3 (error handling) and Phase 4 (Flask UI) are not implemented.
- Uses only the Python standard library (verified on Python 3.9.6).

## Run & Test

```bash
python3 main.py
python3 -m unittest discover -v   # 16 tests
```

## Features & Rules

- **Menu**: `1` Post Assignment · `2` Record Submission · `3` View Submission Status · `4` Exit · `5` Add Student · `6` Grade Submission
- **Statuses**: `On Time` (≤ deadline), `Late` (> deadline), `Pending` (not submitted, ≤ expiry), `Expired` (not submitted, > expiry)
- **Dates**: `YYYY-MM-DD HH:MM` (expiry must be ≥ deadline; submissions after expiry are rejected)
- **Marks**: Positive finite maximum; grades from `0` to `max_marks` inclusive
- **Sample data**: Starts in memory with students `S01`–`S05` and assignment `A01` (*Python Basics*); restarts reset all data

