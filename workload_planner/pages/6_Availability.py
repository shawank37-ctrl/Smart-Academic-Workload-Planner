import streamlit as st
from utils.theme import load_theme
from services.auth_service import verify_token
from repositories.availability_repository import (
    get_availability,
    set_availability
)
from services.workload_service import calculate_workload



load_theme()

st.markdown(
    """
    <div class="page-hero availability-hero">
        <div class="page-hero-icon">◷</div>
        <div class="page-hero-copy">
            <div class="eyebrow">BUILD A REALISTIC STUDY ROUTINE</div>
            <h1>Study Availability</h1>
            <p>Tell us when you are free to study. Your weekly hours help the planner understand your capacity and identify deadline pressure.</p>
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

days = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

try:
    saved_data = get_availability(user_id)
    saved_hours = {
        item["day"]: float(item["available_hours"])
        for item in saved_data
    }
except Exception as error:
    st.error(f"Could not load availability: {error}")
    st.stop()

saved_total = sum(saved_hours.values())
active_days = sum(1 for hours in saved_hours.values() if hours > 0)
summary_left, summary_mid, summary_right = st.columns(3, gap="medium")
summary_left.metric("Saved weekly hours", f"{saved_total:g} hrs")
summary_mid.metric("Days with availability", f"{active_days} / 7")
summary_right.metric("Daily maximum", "24 hrs")

st.markdown(
    '<div class="page-section-title"><h3>Set your weekly hours</h3><p>Choose the number of hours you can realistically study on each day.</p></div>',
    unsafe_allow_html=True,
)

with st.form("availability_form", border=True):
    entered_hours = {}

    columns = st.columns(2)

    for index, day in enumerate(days):
        with columns[index % 2]:
            with st.container(border=True):
                st.markdown(f'<div class="availability-day-label">{day}</div>', unsafe_allow_html=True)
                entered_hours[day] = st.number_input(
                    "Available study hours",
                    min_value=0.0,
                    max_value=24.0,
                    value=saved_hours.get(day, 0.0),
                    step=0.5,
                    key=f"availability_{day}",
                    label_visibility="collapsed",
                )

    submitted = st.form_submit_button(
        "Save Weekly Availability",
        use_container_width=True
    )

    if submitted:
        try:
            for day, hours in entered_hours.items():
                set_availability(user_id, day, hours)

            st.success("Weekly availability saved successfully!")
            st.rerun()
        except Exception as error:
            st.error(f"Could not save availability: {error}")

st.markdown(
    '<div class="page-section-title summary-section-title"><h3>Your weekly workload</h3><p>Compare your saved study capacity with the estimated hours in your incomplete tasks.</p></div>',
    unsafe_allow_html=True,
)

try:
    result = calculate_workload(user_id)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Weekly Task Workload",
        f"{result['total_task_hours']} hours"
    )

    col2.metric(
        "Weekly Available Time",
        f"{result['total_available_hours']} hours"
    )

    col3.metric(
        "Overload",
        f"{result['overload_hours']} hours"
    )

    if result["is_overloaded"]:
        st.error(
            f"You are overloaded by {result['overload_hours']} hours."
        )
    else:
        st.success(
            f"You have {result['remaining_hours']} hours of remaining capacity."
        )

except Exception as error:
    st.error(f"Could not calculate workload: {error}")



