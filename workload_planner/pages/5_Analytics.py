import streamlit as st
from utils.theme import load_theme
import pandas as pd

from services.auth_service import verify_token
from services.analytics_service import get_task_analytics




load_theme()

st.title("Academic Workload Analytics")
st.caption("Track your academic progress and task completion.")

token = st.session_state.get("token")

if not token:
    st.warning("Please log in first.")
    st.stop()

user = verify_token(token)

if not user:
    st.error("Session expired. Please log in again.")
    st.stop()

user_id = user["user_id"]
analytics = get_task_analytics(user_id)

st.subheader("Overall Progress")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Tasks", analytics["total_tasks"])
col2.metric("Completed", analytics["completed_tasks"])
col3.metric("Pending", analytics["pending_tasks"])
col4.metric("In Progress", analytics["in_progress_tasks"])
col5.metric("Overdue", analytics["overdue_tasks"])

st.progress(
    analytics["completion_percentage"] / 100
)

st.write(
    f"**Completion Percentage:** "
    f"{analytics['completion_percentage']}%"
)

st.divider()

st.subheader("Course-wise Progress")

course_progress = analytics["course_progress"]

if course_progress:
    chart_data = pd.DataFrame.from_dict(
        course_progress,
        orient="index"
    )

    chart_data.index.name = "Course"
    chart_data = chart_data.rename(
        columns={
            "total": "Total Tasks",
            "completed": "Completed Tasks"
        }
    )

    st.bar_chart(chart_data)
    st.dataframe(chart_data, use_container_width=True)
else:
    st.info("No tasks available yet. Add tasks to view analytics.")



