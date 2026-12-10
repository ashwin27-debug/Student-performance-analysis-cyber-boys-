# Student Performance Analysis Through Gamification

A professional desktop application built with Python, Tkinter and SQLite.

## Features

- Admin and student login roles
- Student account management
- Subject management
- Assessment and marks recording
- Attendance recording
- Student performance summaries
- Subject-wise performance
- MCQ quiz experience
- XP points, levels and badges
- XP leaderboard
- CSV class report export
- Individual PDF report export
- PBKDF2 password hashing
- Demo data for immediate testing

## Requirements

- Python 3.10 or newer
- Tkinter (included with most standard Windows Python installations)
- Packages in `requirements.txt` for charts/report extensions; PDF export uses ReportLab.

## Setup on Windows

1. Install Python 3.10+ from https://www.python.org/downloads/
2. During installation, enable **Add Python to PATH**.
3. Extract the project ZIP.
4. Open Command Prompt in the extracted folder.
5. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

6. Activate it:

   ```bash
   .venv\Scripts\activate
   ```

7. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

8. Start the application:

   ```bash
   python main.py
   ```

The SQLite database is created automatically at `data/student_performance.db`.

## Demo accounts

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `Admin@123` |
| Student | `student1` | `Student@123` |
| Student | `student2` | `Student@123` |
| Student | `student3` | `Student@123` |

Change demo passwords before using the application with real student information.

## Gamification rules

- Assessment entered by admin: 10 XP
- Attendance marked Present or Late: 2 XP
- Correct quiz answer: 10 XP
- Every 100 XP advances one level
- Badges unlock at 10, 100, 250, 500 and 1000 XP

## Database tables

- users
- subjects
- assessments
- attendance
- quizzes
- questions
- quiz_attempts
- xp_transactions
- badges
- student_badges

## Notes

- Core app features run locally and do not require an internet connection.
- PDF export requires the ReportLab dependency.
- The app stores data locally. Back up the `data` folder regularly.
- This is a substantial academic project starter. Before production deployment, add password-change screens, audit logging, database backups, stronger admin controls and institutional privacy policies.
