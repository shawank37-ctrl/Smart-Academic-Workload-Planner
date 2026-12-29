import streamlit as st
from utils.theme import load_theme
from datetime import date
from services.auth_service import verify_token
from services.course_service import list_courses
from services.task_service import add_task, edit_task, list_tasks, change_task_status, remove_task



load_theme()
st.title("📝 Task Management")
st.caption("Manage assignments, quizzes, exams, projects and presentations.")

if not st.session_state.get("token"):
    st.warning("Please login first.")
    st.stop()

try:
    user = verify_token(st.session_state.token)
    user_id = user["user_id"]
except Exception:
    st.error("Session expired. Please login again.")
    st.stop()

try:
    courses = list_courses(user_id)
except Exception:
    st.error("Could not load courses.")
    st.stop()

if not courses:
    st.warning("Please add a course before creating tasks.")
    st.stop()

course_options = {
    f"{course['course_name']} ({course['course_code']})": course["course_id"]
    for course in courses
}

st.subheader("Add New Task")

with st.form("add_task_form"):
    course_label = st.selectbox("Select Course", list(course_options.keys()))
    title = st.text_input("Task Title", placeholder="e.g. Software Engineering Assignment 1")
    description = st.text_area("Description")
    task_type = st.selectbox(
        "Task Type",
        ["Assignment", "Quiz", "Exam", "Project", "Presentation"]
    )
    due_date = st.date_input("Deadline", value=date.today())
    importance = st.slider("Importance", 1, 5, 3)
    effort = st.number_input("Estimated Effort (hours)", min_value=1.0, max_value=100.0, value=2.0, step=0.5)

    submitted = st.form_submit_button("Add Task", use_container_width=True)

    if submitted:
        try:
            add_task(
                user_id,
                course_options[course_label],
                title,
                description,
                task_type,
                due_date,
                importance,
                effort
            )
            st.success("Task added successfully!")
            st.rerun()
        except ValueError as error:
            st.error(str(error))
        except Exception as error:
            st.error(f"Could not add task: {error}")

st.divider()
st.subheader("My Tasks")

try:
    tasks = list_tasks(user_id)

    if not tasks:
        st.info("No tasks added yet.")
    else:
        st.write(f"Total Tasks: **{len(tasks)}**")

        for task in tasks:
            with st.container(border=True):
                left, right = st.columns([3, 1])

                with left:
                    st.markdown(f"### {task['title']}")
                    st.write(f"Course: {task['course_name']} ({task['course_code']})")
                    st.write(f"Type: {task['task_type']} | Deadline: {task['due_date']}")
                    st.write(f"Importance: {task['importance']}/5 | Effort: {task['estimated_effort']} hours")
                    st.write(f"Urgency: {task['urgency']}/5")

                    priority = task["priority"]
                    st.progress(min(1.0, priority / 100))
                    st.write(f"**Priority: {priority}/100 — {task['level']}**")

                    if task["description"]:
                        st.caption(task["description"])

                with right:
                    status_options = ["pending", "in_progress", "completed"]
                    current_status = task["status"]
                    selected_status = st.selectbox(
                        "Status",
                        status_options,
                        index=status_options.index(current_status),
                        key=f"status_{task['task_id']}"
                    )

                    if selected_status != current_status:
                        try:
                            change_task_status(user_id, task["task_id"], selected_status)
                            st.rerun()
                        except ValueError as error:
                            st.error(str(error))

                    with st.expander("Edit task details"):
                        course_labels = list(course_options.keys())
                        current_course_label = next(
                            label for label, course_id in course_options.items()
                            if course_id == task["course_id"]
                        )
                        with st.form(f"edit_task_form_{task['task_id']}"):
                            edited_course = st.selectbox(
                                "Course", course_labels,
                                index=course_labels.index(current_course_label),
                                key=f"edit_course_{task['task_id']}"
                            )
                            edited_title = st.text_input(
                                "Task Title", value=task["title"],
                                key=f"edit_title_{task['task_id']}"
                            )
                            edited_description = st.text_area(
                                "Description", value=task.get("description", ""),
                                key=f"edit_description_{task['task_id']}"
                            )
                            task_types = ["Assignment", "Quiz", "Exam", "Project", "Presentation"]
                            current_type = task["task_type"].title()
                            edited_type = st.selectbox(
                                "Task Type", task_types,
                                index=task_types.index(current_type) if current_type in task_types else 0,
                                key=f"edit_type_{task['task_id']}"
                            )
                            edited_due_date = st.date_input(
                                "Deadline", value=date.fromisoformat(task["due_date"]),
                                key=f"edit_due_{task['task_id']}"
                            )
                            edited_importance = st.slider(
                                "Importance", 1, 5, int(task["importance"]),
                                key=f"edit_importance_{task['task_id']}"
                            )
                            edited_effort = st.number_input(
                                "Estimated Effort (hours)", min_value=1.0, max_value=100.0,
                                value=float(task["estimated_effort"]), step=0.5,
                                key=f"edit_effort_{task['task_id']}"
                            )
                            if st.form_submit_button("Save Changes", use_container_width=True):
                                try:
                                    edit_task(
                                        user_id, task["task_id"],
                                        course_options[edited_course], edited_title,
                                        edited_description, edited_type, edited_due_date,
                                        edited_importance, edited_effort
                                    )
                                    st.success("Task details updated.")
                                    st.rerun()
                                except ValueError as error:
                                    st.error(str(error))

                    if st.button("Delete Task", key=f"delete_task_{task['task_id']}"):
                        try:
                            remove_task(user_id, task["task_id"])
                            st.success("Task deleted.")
                            st.rerun()
                        except Exception:
                            st.error("Task cannot be deleted. It may have dependencies.")
except Exception as error:
    st.error(f"Could not load tasks: {error}")

