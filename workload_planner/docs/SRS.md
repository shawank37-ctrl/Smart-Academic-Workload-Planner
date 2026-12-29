# Software Requirements Specification (SRS)

## Smart Academic Workload Planner

**University:** SZABIST University Larkana  
**Department:** Computer Science  
**Course:** CSC3109 – Introduction to Software Engineering  
**Instructor:** Abdul Muqtadar  
**Version:** 1.1 – Simplified

---

## 1. Introduction

### 1.1 Purpose
This document explains what the Smart Academic Workload Planner should do. It is made to help students organize courses, tasks, deadlines and study time in one place.

### 1.2 Problem
Students have assignments, quizzes, exams and projects from different courses. It can be difficult to decide what to do first and manage deadlines. This application helps students plan their academic work.

### 1.3 Main Objectives
- Keep courses and academic tasks organized.
- Show which tasks need attention first.
- Calculate the student's workload.
- Identify deadline conflicts.
- Suggest a study schedule.
- Track progress and protect each user's data.

## 2. System Overview

The application is built with **Python**, **Streamlit** and **SQLite**. Students use it through a web browser on the same computer or local network setup. Each student has a separate account and their own data.

### Main User

**Student:** Can create an account, log in, manage courses and tasks, set available study time, view suggestions and track progress.

### Main Functions

- **Registration and Login:** Students create an account and sign in.
- **Course Management:** Students add, view, update and delete courses.
- **Task Management:** Students add, view, update and delete academic tasks.
- **Priority:** The system uses importance, urgency and effort to help rank tasks.
- **Workload:** The system totals pending work and compares it with available study time.
- **Deadline Conflicts:** The system highlights tasks that may be difficult to complete on time.
- **Study Schedule:** The system suggests when tasks can be studied, using saved availability.
- **Task Dependencies:** A task can be linked to a prerequisite task. The prerequisite must be completed first.
- **Analytics:** Students can view task and progress summaries.
- **Logout:** Students can safely end their session.

## 3. Functional Requirements

| ID | Requirement | Simple explanation |
|---|---|---|
| FR-01 | Course and Task Management | Students can add, view, edit and delete courses and tasks. |
| FR-02 | Task Priority | The system calculates a priority using importance, urgency and effort. |
| FR-03 | Workload Analysis | The system shows pending work and compares it with available study hours. |
| FR-04 | Deadline Conflict Detection | The system identifies possible deadline and workload conflicts. |
| FR-05 | Study Schedule | The system creates a suggested study plan from tasks and availability. |
| FR-06 | Task Dependencies | The system prevents a task from being completed before its required task. |
| FR-07 | Progress Analytics | Students can view summaries of their academic progress. |
| FR-08 | Registration and Login | New students can register and existing students can log in. |
| FR-09 | Secure Authentication | The system checks the user's signed and unexpired login token. |
| FR-10 | Student Pages and Access Control | The app provides separate pages for student activities and protects each student’s data. |
| FR-11 | Logout and Session Handling | Students can log out and the session is cleared. |

## 4. Non-Functional Requirements

These describe how the system should work.

| ID | Requirement | Simple explanation |
|---|---|---|
| NFR-01 | Usability | Pages and options should be easy to understand. |
| NFR-02 | Maintainability | Code should be organized so it is easier to update. |
| NFR-03 | Modularity | Different features should be kept in separate modules. |
| NFR-04 | Reliability | The system should give correct results for valid input. |
| NFR-05 | Data Integrity | Saved records should remain consistent and correctly linked. |
| NFR-06 | Portability | The project should run on a computer with the required Python setup. |
| NFR-07 | Traceability | Requirements should be linked to tests. |
| NFR-08 | Privacy | One student must not see another student's private records. |

## 5. Basic Use Cases

| Use case | What the student does | System response |
|---|---|---|
| Register | Enters account details | Creates a new account if details are valid. |
| Login | Enters username and password | Checks details and opens the dashboard. |
| Manage Courses | Adds or changes a course | Saves the course. |
| Manage Tasks | Adds or changes a task | Saves the task under the selected course. |
| View Priority | Opens the task list | Shows task priority. |
| Check Workload | Opens workload section | Shows pending workload. |
| Check Conflicts | Opens conflict section | Shows possible deadline conflicts. |
| Generate Schedule | Requests a study plan | Shows a suggested schedule. |
| View Analytics | Opens analytics | Shows progress information. |
| Logout | Selects logout | Ends the current session. |

## 6. Assumptions and Limitations

- The student has a computer with Python and the required project packages installed.
- The application uses a local SQLite database.
- Students enter correct course, task and availability information.
- The schedule is a suggestion; students can make their own decisions.
- Cloud hosting, a mobile application and third-party integrations are not part of this project.

## 7. Acceptance Criteria

The project is acceptable when:
1. A student can register and log in.
2. Students can manage their own courses and tasks.
3. Task priority and workload are displayed.
4. Possible deadline conflicts can be identified.
5. A study schedule can be generated.
6. Task dependencies are checked.
7. Progress analytics are displayed.
8. Users cannot access another user's records.
9. Logout ends the session.
10. Automated tests run successfully.

## 8. Conclusion

The Smart Academic Workload Planner provides students with one place to organize academic work, understand workload and plan study time. This SRS lists the main functions and quality requirements of the application.
