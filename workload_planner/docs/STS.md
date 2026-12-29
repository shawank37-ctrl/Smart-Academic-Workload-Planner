# Software Test Specification (STS)

## Smart Academic Workload Planner

**University:** SZABIST University Larkana  
**Department:** Computer Science  
**Course:** CSC3109 – Introduction to Software Engineering  
**Instructor:** Abdul Muqtadar  
**Version:** 1.1 – Simplified

---

## 1. Introduction

### 1.1 Purpose
This document explains how the Smart Academic Workload Planner is tested. Testing checks that the features work correctly and that users' data stays protected.

### 1.2 What We Test
- Registration and login.
- Password hashing and login token checks.
- User data protection.
- Course and task operations.
- Priority and workload calculations.
- Deadline conflict detection.
- Task dependencies and study schedule.
- Progress analytics.

## 2. Testing Method

### 2.1 Unit Testing
Unit testing checks one feature or function at a time. For example, we test whether the priority service gives the expected result.

### 2.2 Integration Testing
Integration testing checks whether different parts work together. For example, we create a course, add a task to it, save the task and then retrieve it.

### 2.3 Security Testing
Security tests check that:
- Passwords are not stored as plain text.
- Incorrect login details are rejected.
- Missing, expired or invalid tokens are rejected.
- One student cannot access another student's records.
- Protected actions require a valid login.

### 2.4 Automated Testing and CI
The project uses **Pytest** for automated tests. **GitHub Actions** runs the test suite when code is pushed to the repository or a pull request is created. This helps check that code changes do not break existing features.

## 3. Test Environment

| Item | Used in this project |
|---|---|
| Programming language | Python |
| User interface | Streamlit |
| Database | SQLite |
| Test framework | Pytest |
| Code repository | GitHub |
| Automated test service | GitHub Actions |

## 4. Test Data

The tests use separate test data and a test database so that test runs do not damage the student's normal application data. Sample data includes users, courses, tasks, study availability and task dependencies.

The demo accounts created by the seed script are for demonstrating the application. They are separate from the test accounts used by automated tests.

## 5. Main Test Cases

| Test ID | Feature | Test action | Expected result |
|---|---|---|---|
| TC-01 | Registration | Register with valid details | Account is created. |
| TC-02 | Login | Enter correct login details | Student reaches the dashboard. |
| TC-03 | Invalid Login | Enter incorrect password | Login is rejected. |
| TC-04 | Password Security | Check saved password value | Password is stored as a hash. |
| TC-05 | JWT Validation | Use a missing, expired or invalid token | Access is rejected. |
| TC-06 | User Authorization | Try to access another user's record | Access is rejected. |
| TC-07 | Courses | Add, edit and delete a course | Course changes are saved correctly. |
| TC-08 | Tasks | Add and update a task | Task information is saved correctly. |
| TC-09 | Priority | Calculate priority from task values | A priority score and level are returned. |
| TC-10 | Workload | Add pending and completed tasks | Pending workload is calculated correctly. |
| TC-11 | Deadline Conflicts | Check tasks with deadlines and available hours | Possible conflicts are identified. |
| TC-12 | Dependencies | Try to complete a task before its prerequisite | Completion is blocked. |
| TC-13 | Study Schedule | Generate a plan using tasks and availability | A suggested schedule is returned. |
| TC-14 | Analytics | Open progress analytics | Progress information is displayed. |
| TC-15 | Logout | Select logout | Session is cleared and protected pages require login. |

## 6. Integration Test Examples

| Test ID | Steps | Expected result |
|---|---|---|
| IT-01 | Register, then log in | New user can sign in. |
| IT-02 | Log in, then open dashboard | Valid user can access the dashboard. |
| IT-03 | Add a course, then add a task | Task is saved under the selected course. |
| IT-04 | Save a task, then view workload | Saved pending task is included in workload. |
| IT-05 | Save availability, then generate schedule | Schedule uses saved availability. |
| IT-06 | Add a prerequisite, then try task completion | Incomplete prerequisite blocks completion. |
| IT-07 | Log out, then open a protected page | User must log in again. |

## 7. Requirement-to-Test Mapping

| Requirement | Related tests |
|---|---|
| FR-01 Course and Task Management | TC-07, TC-08, IT-03 |
| FR-02 Task Priority | TC-09 |
| FR-03 Workload Analysis | TC-10, IT-04 |
| FR-04 Deadline Conflict Detection | TC-11 |
| FR-05 Study Schedule | TC-13, IT-05 |
| FR-06 Task Dependencies | TC-12, IT-06 |
| FR-07 Progress Analytics | TC-14 |
| FR-08 Registration and Login | TC-01, TC-02, TC-03, IT-01 |
| FR-09 Secure Authentication | TC-04, TC-05, IT-02 |
| FR-10 Student Pages and Access Control | TC-06, IT-02 |
| FR-11 Logout and Session Handling | TC-15, IT-07 |

## 8. Test Execution Results

The automated test suite was run using Pytest. The latest verified project test result recorded for this submission is:

```text
59 passed
```

The GitHub Actions workflow also completed successfully with all 59 tests passing. This confirms that the automated tests passed in that run. A screenshot or link to the successful GitHub Actions run can be attached as submission evidence.

| Test run | Result |
|---|---|
| Automated Pytest suite | 59 passed |
| GitHub Actions | Successful – 59 tests passed |

## 9. Defect Reporting

If a test fails, the tester should record:
- Test ID and feature name.
- Steps used to reproduce the issue.
- Expected result.
- Actual result.
- Error message or screenshot, if available.

The developer then fixes the issue and runs the tests again.

## 10. Test Completion Criteria

Testing is considered successful for this test run when:
1. The automated test suite completes without failures.
2. The expected results are received for the tested features.
3. Authentication and user data protection tests pass.
4. GitHub Actions completes successfully.

## 11. Conclusion

Testing checks that the planner's main features work as expected. Pytest checks individual and connected features, while GitHub Actions runs the tests automatically after repository changes. The latest verified result for this project is 59 passing tests.
