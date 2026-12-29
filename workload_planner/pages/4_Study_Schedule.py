import streamlit as st
from utils.theme import load_theme
import pandas as pd

from services.auth_service import verify_token
from services.schedule_service import generate_study_schedule



load_theme()

st.title("Study Schedule Generation")
st.caption("Generate a 7-day study plan based on deadlines, priorities and availability.")

token = st.session_state.get("token")

if not token:
    st.warning("Please log in first.")
    st.stop()

try:
    user = verify_token(token)

    if not user:
        st.error("Your session is invalid. Please log in again.")
        st.stop()

    user_id = user["user_id"]

except Exception:
    st.error("Your session has expired. Please log in again.")
    st.stop()


st.subheader("Generate your weekly study plan")

start_date = st.date_input(
    "Schedule starting date"
)

if st.button("Generate Study Schedule", type="primary"):

    try:
        result = generate_study_schedule(
            user_id,
            start_date=start_date,
            days=7
        )

        st.session_state["generated_schedule"] = result

    except Exception as error:
        st.error(str(error))


result = st.session_state.get("generated_schedule")

if result:

    st.divider()
    st.subheader("Your 7-Day Study Plan")

    st.write(
        f'Period: {result["start_date"]} to {result["end_date"]}'
    )

    total_scheduled = 0.0

    for day in result["daily_schedule"]:

        with st.expander(
            f'{day["day"]} - {day["date"]}',
            expanded=True
        ):

            col1, col2 = st.columns(2)

            col1.metric(
                "Available Hours",
                day["available_hours"]
            )

            col2.metric(
                "Scheduled Hours",
                day["scheduled_hours"]
            )

            total_scheduled += day["scheduled_hours"]

            if day["tasks"]:
                st.dataframe(
                    pd.DataFrame(day["tasks"]),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No tasks scheduled for this day.")

    st.divider()

    st.metric("Total Scheduled Hours", round(total_scheduled, 2))

    st.subheader("Unscheduled Tasks")

    if result["unscheduled_tasks"]:

        st.warning(
            "Some tasks could not be scheduled. Review the reasons below."
        )

        st.dataframe(
            pd.DataFrame(result["unscheduled_tasks"]),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success("All eligible tasks were scheduled successfully.")

else:
    st.info("Select a starting date and click Generate Study Schedule.")

