# Smart Academic Workload Planner

A local, multi-user academic planning application built with Python, Streamlit and SQLite. It helps students manage courses and tasks, prioritize work, compare workload with study availability, detect deadline pressure, generate a dependency-aware study plan and monitor progress.

## Features

- Account registration and login with Werkzeug password hashing.
- Signed JWT sessions (HS256, 12-hour expiry) and user-scoped data access.
- Course and task create, read, update and delete workflows (including editing task details).
- Task priority based on urgency, importance and estimated effort.
- Weekly workload and daily availability comparison.
- Deadline/capacity conflict checkpoints.
- Study schedule suggestions that respect daily capacity and prerequisite order; unscheduled tasks are reported.
- Task dependency flows displayed as **Prerequisite → Dependent task**. A dependent task cannot be completed before its prerequisites.
- Progress analytics for completed, pending, in-progress and overdue tasks.
- Automated unit and integration tests plus a GitHub Actions CI workflow.

## Requirements

- Python 3.10 or newer (Python 3.11 is recommended).
- Windows, macOS or Linux.

## Setup (Windows PowerShell)

Open a terminal in the folder containing `app.py`:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m streamlit run app.py
```

Activation is optional. The direct `venv\Scripts\python.exe` commands also work when PowerShell blocks `Activate.ps1`.

## Setup (macOS/Linux)

```bash
python3 -m venv venv
./venv/bin/python -m pip install -r requirements.txt
./venv/bin/python -m streamlit run app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501).

## Database and demonstration data

The SQLite database is created at `data/workload_planner.db` when the application initializes. To create the assignment demonstration dataset, run this once from the project root:

```powershell
.\venv\Scripts\python.exe -m database.seed_data
```

The seed script creates two demonstration accounts, each with six courses and eight tasks per course, plus weekly availability and a sample prerequisite relationship. Newly created demo accounts use:

- Usernames: `demo_student_one` and `demo_student_two`
- Password: `DemoPass123!`

Change or remove these demonstration accounts before using the application with private information. The seed script skips an account if it already has courses, so it will not duplicate that account's sample data.

For a fresh personal account, use **Create Account** on the landing page.

## Run tests

Tests use a temporary SQLite database via pytest fixtures; they do not use or modify the demonstration database.

```powershell
.\venv\Scripts\python.exe -m pytest -v
```

## Project structure

```text
app.py                 Streamlit entry point and authenticated navigation
pages/                 Dashboard and student workflow pages
services/              Business rules: auth, priority, workload, conflicts, schedule, analytics, dependencies
repositories/           SQLite data-access functions
database/               Schema, initialization and demo seed script
data/                   Local SQLite database (not committed)
components/              Shared presentation components
utils/                   Validation, security and theme helpers
assets/                  Stylesheet
docs/                    SRS, SDS, STS and design diagrams
tests/                   Isolated automated tests
.github/workflows/       GitHub Actions test workflow
```

## Security and configuration

The default JWT secret is intended only for local development. Set a strong `JWT_SECRET` environment variable before sharing or using the application beyond a classroom demonstration. Never commit real secrets, personal database files or virtual environments.

## Scope note

This is a locally running academic project. Study plans are recommendations generated when the user requests a schedule; they are not background calendar events and do not automatically mark tasks complete. Saved task status, availability and dependent-task readiness are recalculated when the relevant page reruns after an action.
