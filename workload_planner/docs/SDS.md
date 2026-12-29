# Software Design Specification (SDS)

## Smart Academic Workload Planner

**University:** SZABIST University Larkana  
**Department:** Computer Science  
**Course:** CSC3109 – Introduction to Software Engineering  
**Instructor:** Abdul Muqtadar  
**Version:** 1.1 – Simplified

---

## 1. Introduction

### 1.1 Purpose
This document explains how the Smart Academic Workload Planner is built. The SRS tells us what the system should do; the SDS explains how the main parts work together.

### 1.2 Technologies

| Technology | Use |
|---|---|
| Python | Main programming language |
| Streamlit | Screens and user interface |
| SQLite | Stores users, courses, tasks and related data |
| Pytest | Runs automated tests |
| JWT | Helps verify login sessions |

## 2. System Architecture

The project uses a **layered structure**. This means the application is divided into parts, and each part has its own job.

1. **User Interface:** Streamlit pages show forms, tables, dashboard and results.
2. **Authentication and Authorization:** Checks who has logged in and which records they can use.
3. **Services:** Contains the main rules for courses, tasks, priority, workload, conflicts, schedule and analytics.
4. **Repositories and Database:** Read and save information in SQLite.

### Simple Flow

`Student → Streamlit Pages → Services → Repositories → SQLite Database`

The result is then shown back to the student through the Streamlit pages.

## 3. Main Modules

| Module | Its job |
|---|---|
| `app.py` | Starts the application and manages the login state. |
| Authentication Service | Registers users, checks passwords and creates login tokens. |
| Authorization Service | Checks that a user can access only their own data. |
| Course Service | Handles course operations. |
| Task Service | Handles task operations and task information. |
| Priority Service | Calculates task priority. |
| Workload Service | Calculates pending workload. |
| Conflict Service | Finds possible deadline and workload conflicts. |
| Dependency Service | Checks prerequisite tasks. |
| Schedule Service | Prepares a suggested study schedule. |
| Analytics Service | Prepares progress summaries. |
| Repositories | Communicate with the database. |

## 4. Database Design

The application uses **SQLite**, a small database stored as a local file.

| Table | What it stores |
|---|---|
| `users` | Usernames and securely hashed passwords. |
| `courses` | Courses created by each student. |
| `tasks` | Assignments, quizzes, exams and other tasks. |
| `availability` | Days and study hours available to a student. |
| `task_dependencies` | Links between a task and its prerequisite. |

### Main Relationships

- One user can have many courses.
- One user can have many tasks.
- One course can have many tasks.
- A user can save availability for different days.
- A task can depend on another task.

The database stores user ownership with records so that data can be kept separate.

## 5. Login and Data Security

1. A student registers with account details.
2. The password is saved as a **hash**, not as plain text.
3. During login, the system checks the entered password.
4. If the details are correct, the system creates a signed JWT login token.
5. The application checks the token before allowing protected actions.
6. The system checks record ownership before showing or changing data.
7. Logout clears the active session.

**In simple words:** Login confirms who the student is; authorization checks which data that student is allowed to use.

## 6. Main Calculations and Rules

### 6.1 Task Priority

The system uses three values:
- **Importance:** How important the task is.
- **Urgency:** How soon the deadline is.
- **Effort:** How much work the task needs.

These values are used by the priority service to calculate a score and priority level. A higher score means the task needs more attention. The calculation is handled in `priority_service.py`.

### 6.2 Workload

The workload service adds the estimated hours of pending tasks. Completed tasks are not counted as pending work. The result is compared with the student's saved study availability.

### 6.3 Deadline Conflicts

The conflict service checks task deadlines and the available time. It warns the student when the planned workload may be difficult to complete within the available time.

### 6.4 Study Schedule

The schedule service uses pending tasks, due dates, estimated effort and available study hours. It creates a suggested plan within the supported planning period. It also respects task prerequisites.

### 6.5 Task Dependencies

A prerequisite is a task that must be completed before another task. The system does not allow a task to depend on itself or create a circular dependency. A dependent task cannot be marked complete until its prerequisite is complete.

## 7. Diagrams

The project includes these design diagrams in the `docs/diagrams/` folder:

- `use_case.md` – shows what the student can do in the system.
- `class_diagram.md` – shows the main classes and their relationships.
- `sequence_diagram.md` – shows the steps in selected processes, such as login and task creation.
- `er_diagram.md` – shows database tables and their relationships.

These diagrams support the written design and can be opened from the project repository.

## 8. Validation and Error Handling

The application checks user input before saving it. For example, it checks required fields, valid values, duplicate course information and task dependency rules. If information is invalid, the application shows an error instead of saving incorrect data.

## 9. Conclusion

The application is divided into simple modules. Streamlit handles the screens, services handle the rules, repositories handle database access, and SQLite stores the information. This design makes the project easier to understand, test and update.
