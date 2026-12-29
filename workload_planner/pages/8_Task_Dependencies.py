import streamlit as st
from utils.theme import load_theme

from services.auth_service import verify_token
from services.task_service import list_tasks
from services.dependency_service import create_task_dependency, list_task_dependencies

load_theme()

st.title("Task Dependencies")
st.caption("See which task must be completed first, and what becomes available next.")

token = st.session_state.get("token")
if not token:
    st.warning("Please log in first.")
    st.stop()

try:
    user = verify_token(token)
    user_id = user["user_id"]
except Exception:
    st.error("Your session has expired. Please log in again.")
    st.stop()

# Read current records on every Streamlit rerun so dependency states reflect
# the latest task status saved from the Tasks page.
tasks = list_tasks(user_id)
if len(tasks) < 2:
    st.info("You need at least two tasks before creating a dependency.")
    st.stop()


def task_label(task):
    return f"{task['title']} — {task.get('course_code', 'Course')} (ID: {task['task_id']})"


task_options = {task_label(task): task["task_id"] for task in tasks}

st.subheader("Create a dependency")
st.write("Choose the task that must happen first, then choose the task that depends on it.")
with st.form("dependency_form"):
    prerequisite_label = st.selectbox("1. Prerequisite — complete this first", list(task_options.keys()))
    dependent_label = st.selectbox("2. Dependent task — do this afterward", list(task_options.keys()))
    submitted = st.form_submit_button("Save Dependency", use_container_width=True)
    if submitted:
        try:
            create_task_dependency(user_id, task_options[prerequisite_label], task_options[dependent_label])
            st.success("Dependency saved. The arrow below shows the required order.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))

st.divider()
st.subheader("Existing dependency flows")
st.caption("Read every flow from left to right: prerequisite → dependent task.")
dependencies = list_task_dependencies(user_id)
if not dependencies:
    st.info("No dependencies created yet.")
else:
    task_lookup = {task["task_id"]: task for task in tasks}
    for dependency in dependencies:
        prerequisite = task_lookup.get(dependency["prerequisite_task_id"])
        dependent = task_lookup.get(dependency["dependent_task_id"])
        if not prerequisite or not dependent:
            continue

        prerequisite_done = prerequisite["status"] == "completed"
        dependent_done = dependent["status"] == "completed"
        left, arrow, right = st.columns([5, 1, 5])

        with left:
            with st.container(border=True):
                st.markdown("**PREREQUISITE · DO FIRST**")
                st.markdown(f"### {prerequisite['title']}")
                st.caption(f"{prerequisite.get('course_code', 'Course')} · {prerequisite['due_date']}")
                if prerequisite_done:
                    st.success("Completed")
                else:
                    st.warning(f"{prerequisite['status'].replace('_', ' ').title()} — finish this first")

        with arrow:
            st.markdown("<div style='text-align:center;font-size:30px;color:#5578E8;font-weight:700;'>→</div>", unsafe_allow_html=True)
            st.caption("THEN")

        with right:
            with st.container(border=True):
                st.markdown("**DEPENDENT · DO AFTER**")
                st.markdown(f"### {dependent['title']}")
                st.caption(f"{dependent.get('course_code', 'Course')} · {dependent['due_date']}")
                if dependent_done:
                    st.success("Completed")
                elif prerequisite_done:
                    st.success("Ready — prerequisite completed")
                else:
                    st.info("Blocked until prerequisite is completed")

        if not prerequisite_done and not dependent_done:
            st.caption("Next action: complete the prerequisite task first. The dependent task cannot be marked Completed before that.")
        st.markdown(" ")

st.divider()
st.info("Live update behaviour: when you change a task's status in Academics → Tasks, this page reloads the latest saved status. A dependent task becomes Ready once all its prerequisites are completed.")
