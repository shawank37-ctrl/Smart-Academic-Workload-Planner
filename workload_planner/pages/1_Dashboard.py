import streamlit as st
from utils.theme import load_theme
from datetime import date
from html import escape

from services.auth_service import verify_token
from services.course_service import list_courses
from services.task_service import list_tasks
from services.workload_service import calculate_workload

load_theme()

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
    tasks = list_tasks(user_id)
    workload = calculate_workload(user_id)

    pending = [t for t in tasks if t["status"] == "pending"]
    in_progress = [t for t in tasks if t["status"] == "in_progress"]
    completed = [t for t in tasks if t["status"] == "completed"]
    today = date.today()
    overdue = [t for t in tasks if t["status"] != "completed" and date.fromisoformat(t["due_date"]) < today]
    upcoming = [t for t in tasks if t["status"] != "completed" and date.fromisoformat(t["due_date"]) >= today]
    upcoming.sort(key=lambda t: t["due_date"])

    total = len(tasks)
    completion_rate = len(completed) / total if total else 0
    username = escape(str(user.get("username", "Student")))

    st.markdown(
        f'''<div class="dashboard-hero">
            <div><div class="eyebrow">YOUR ACADEMIC OVERVIEW</div>
            <h1>Welcome back, {username} <span>✦</span></h1>
            <p>Here’s your study space at a glance. A little planning today goes a long way.</p></div>
            <div class="hero-mark">✧</div>
        </div>''',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-heading"><div><h3>Semester snapshot</h3><p>Your academic activity in one view</p></div></div>', unsafe_allow_html=True)
    metrics = [
        ("📚", "COURSES", len(courses), "Your active subjects", "blue"),
        ("📝", "TOTAL TASKS", total, "All recorded tasks", "purple"),
        ("◷", "PENDING", len(pending), "Waiting to be started", "amber"),
        ("✓", "COMPLETED", len(completed), f"{completion_rate * 100:.0f}% completion", "mint"),
    ]
    cols = st.columns(4, gap="medium")
    for col, (icon, label, value, note, tone) in zip(cols, metrics):
        with col:
            st.markdown(
                f'<div class="metric-card {tone}"><div class="metric-top"><span class="metric-icon">{icon}</span><span class="metric-label">{label}</span></div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
                unsafe_allow_html=True,
            )

    st.markdown('<div class="section-heading"><div><h3>Workload & progress</h3><p>Balance your estimated work with available study time</p></div></div>', unsafe_allow_html=True)
    left, right = st.columns([1.15, 0.85], gap="large")
    with left:
        task_hours = workload["total_task_hours"]
        available_hours = workload["total_available_hours"]
        overload = workload["overload_hours"]
        capacity = min(1.0, task_hours / available_hours) if available_hours > 0 else (1.0 if task_hours else 0.0)
        workload_tone = "overloaded" if workload["is_overloaded"] else "balanced"
        status_text = f"Over capacity by {overload:g} hours" if workload["is_overloaded"] else "Within your available capacity"
        st.markdown(
            f'''<div class="panel-card workload-card"><div class="panel-head"><div><span class="eyebrow">WEEKLY CAPACITY</span><h4>Workload overview</h4></div><span class="status-pill {workload_tone}">{status_text}</span></div>
            <div class="workload-numbers"><div><strong>{task_hours:g}<small> hrs</small></strong><span>Task workload</span></div><div><strong>{available_hours:g}<small> hrs</small></strong><span>Available time</span></div></div>
            <div class="capacity-track"><div class="capacity-fill {workload_tone}" style="width:{capacity * 100:.1f}%"></div></div>
            <div class="capacity-caption"><span>Estimated workload</span><span>{capacity * 100:.0f}% of available time</span></div></div>''',
            unsafe_allow_html=True,
        )
    with right:
        st.markdown('<div class="panel-card progress-card"><span class="eyebrow">TASK COMPLETION</span><h4>Progress so far</h4>', unsafe_allow_html=True)
        st.markdown(f'<div class="progress-big">{completion_rate * 100:.0f}<small>%</small></div><div class="progress-sub">{len(completed)} of {total} tasks completed</div>', unsafe_allow_html=True)
        st.progress(completion_rate)
        st.markdown(f'<div class="status-row"><span><i class="dot pending-dot"></i>Pending</span><b>{len(pending)}</b></div><div class="status-row"><span><i class="dot progress-dot"></i>In progress</span><b>{len(in_progress)}</b></div><div class="status-row"><span><i class="dot done-dot"></i>Completed</span><b>{len(completed)}</b></div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-heading"><div><h3>What needs your attention</h3><p>Keep an eye on deadlines coming up next</p></div></div>', unsafe_allow_html=True)
    deadline_col, attention_col = st.columns([1.2, 0.8], gap="large")
    with deadline_col:
        st.markdown('<div class="panel-card deadline-panel"><h4>Upcoming deadlines</h4><p class="panel-subtitle">Your next five incomplete tasks</p>', unsafe_allow_html=True)
        if upcoming:
            for task in upcoming[:5]:
                due = date.fromisoformat(task["due_date"])
                days_left = (due - today).days
                when = "Due today" if days_left == 0 else (f"{days_left} days left" if days_left > 0 else "Overdue")
                course = escape(str(task.get("course_code", task.get("course_name", "Course"))))
                title = escape(str(task["title"]))
                level = escape(str(task.get("level", "Normal")))
                st.markdown(f'<div class="deadline-item"><div class="deadline-date"><b>{due.strftime("%d")}</b><span>{due.strftime("%b").upper()}</span></div><div class="deadline-info"><b>{title}</b><span>{course} · {when}</span></div><span class="priority-tag">{level}</span></div>', unsafe_allow_html=True)
        else:
            st.info("No upcoming incomplete tasks. Add tasks to see your deadlines here.")
        st.markdown('</div>', unsafe_allow_html=True)
    with attention_col:
        st.markdown('<div class="panel-card attention-panel"><h4>Quick attention</h4><p class="panel-subtitle">A quick check of your workload</p>', unsafe_allow_html=True)
        if overdue:
            st.markdown(f'<div class="attention-alert"><span>!</span><div><b>{len(overdue)} overdue task(s)</b><small>Review these deadlines and update your plan.</small></div></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="attention-good"><span>✓</span><div><b>You’re clear on overdue tasks</b><small>No incomplete task is past its deadline.</small></div></div>', unsafe_allow_html=True)
        if workload["is_overloaded"]:
            st.markdown(f'<div class="attention-alert"><span>↗</span><div><b>Workload is above capacity</b><small>{overload:g} more hours than your available time.</small></div></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="attention-good"><span>✓</span><div><b>Capacity looks balanced</b><small>Your task hours fit your available study time.</small></div></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

except Exception as error:
    st.error(f"Could not load dashboard: {error}")
