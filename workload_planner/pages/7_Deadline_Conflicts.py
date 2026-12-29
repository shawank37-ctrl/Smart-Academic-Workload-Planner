import streamlit as st
from utils.theme import load_theme

from services.auth_service import verify_token
from services.conflict_service import detect_deadline_conflicts, detect_dependency_deadline_conflicts



load_theme()

st.markdown(
    """
    <div class="page-hero conflict-hero">
        <div class="page-hero-icon">✦</div>
        <div class="page-hero-copy">
            <div class="eyebrow">STAY AHEAD OF YOUR DEADLINES</div>
            <h1>Deadline Conflict Detection</h1>
            <p>See whether your remaining study time is enough for the work due by each deadline, so you can spot pressure early.</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if not st.session_state.get("token"):
    st.warning("Please login first.")
    st.stop()

try:
    user = verify_token(st.session_state.token)
    user_id = user["user_id"]
except Exception:
    st.error("Session expired. Please login again.")
    st.stop()

st.markdown(
    '<div class="page-section-title"><h3>Your deadline overview</h3><p>Each checkpoint includes all incomplete tasks due on or before that date.</p></div>',
    unsafe_allow_html=True,
)

try:
    results = detect_deadline_conflicts(user_id)

    if not results:
        st.success("You have no incomplete tasks with deadlines to check. Add tasks to see your deadline overview here.")
        st.stop()

    conflict_count = sum(1 for item in results if item["is_conflict"])
    clear_count = len(results) - conflict_count
    top_a, top_b, top_c = st.columns(3, gap="medium")
    top_a.metric("Deadline checkpoints", len(results))
    top_b.metric("Conflicts found", conflict_count)
    top_c.metric("Within capacity", clear_count)

    for result in results:
        with st.container(border=True):
            st.markdown(
                f'<div class="conflict-card-heading"><div><span class="eyebrow">DEADLINE CHECKPOINT</span><h3>{result["deadline"]}</h3></div><span class="conflict-status {"needs-attention" if result["is_conflict"] else "on-track"}">{"Needs attention" if result["is_conflict"] else "Within capacity"}</span></div>',
                unsafe_allow_html=True,
            )

            col1, col2, col3 = st.columns(3, gap="medium")

            col1.metric(
                "Required Work",
                f"{result['required_hours']} hours"
            )

            col2.metric(
                "Available Time",
                f"{result['available_hours']} hours"
            )

            col3.metric(
                "Overload",
                f"{result['overload_hours']} hours"
            )

            st.markdown(
                f'<div class="conflict-task-count">{result["task_count"]} incomplete task(s) included in this checkpoint</div>',
                unsafe_allow_html=True,
            )

            if result["is_conflict"]:
                st.error(
                    f"You need {result['overload_hours']} additional study hours before this deadline. Review your availability or plan your tasks."
                )
            else:
                st.success("Your available study time is sufficient for the tasks due by this date.")

    st.divider()
    st.subheader("Dependency deadline checks")
    st.caption("This also checks whether prerequisite work and its dependent task can fit before the dependent task's deadline.")
    dependency_results = detect_dependency_deadline_conflicts(user_id)
    if not dependency_results:
        st.info("No incomplete dependent tasks need a separate deadline check.")
    else:
        for item in dependency_results:
            with st.container(border=True):
                st.markdown(f"**{item['dependent_task']}** · Deadline: {item['deadline']}")
                if item["prerequisite_tasks"]:
                    st.write("Prerequisite chain: " + " → ".join(item["prerequisite_tasks"]) + " → " + item["dependent_task"])
                else:
                    st.write("No incomplete prerequisite tasks remain.")
                a, b, c = st.columns(3)
                a.metric("Required chain work", f"{item['required_hours']} hrs")
                b.metric("Available time", f"{item['available_hours']} hrs")
                c.metric("Overload", f"{item['overload_hours']} hrs")
                if item["is_conflict"]:
                    st.error("The prerequisite chain does not fit within the available time before this deadline.")
                else:
                    st.success("The prerequisite chain fits within the available time before this deadline.")

except Exception as error:
    st.error(f"Could not detect deadline conflicts: {error}")



