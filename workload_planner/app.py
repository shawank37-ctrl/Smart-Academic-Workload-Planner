import streamlit as st
from services.auth_service import register_user, login_user, verify_token
from utils.theme import load_theme
from database.db import initialize_database

st.set_page_config(
    page_title="Smart Academic Workload Planner",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Create the local SQLite schema automatically on first launch.
initialize_database()
load_theme()

if "token" not in st.session_state:
    st.session_state.token = None
if "user" not in st.session_state:
    st.session_state.user = None


def show_auth():
    st.markdown(
        """
        <div class="auth-hero auth-hero-centered">
            <div class="auth-kicker">YOUR STUDY SPACE, ORGANIZED</div>
            <h1>Smart Academic<br><span>Workload Planner</span></h1>
            <p>Bring courses, deadlines and study time together in one calm, focused workspace.</p>
            <div class="auth-pills">
                <span>✦ Plan clearly</span>
                <span>◷ Stay on track</span>
                <span>✓ Make progress</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Keep the login and registration panel centered instead of placing it
    # at the far side of the landing page.
    left, center, right = st.columns([1, 1.55, 1], gap="large")
    with center:
        with st.container(border=True):
            login_tab, register_tab = st.tabs(["Login", "Create Account"])
            with login_tab:
                st.subheader("Welcome back")
                st.caption("Log in to open your personal academic workspace.")
                username = st.text_input("Username", key="login_username")
                password = st.text_input("Password", type="password", key="login_password")
                if st.button("Login to workspace", use_container_width=True):
                    try:
                        result = login_user(username, password)
                        st.session_state.token = result["token"]
                        st.session_state.user = {"user_id": result["user_id"], "username": result["username"]}
                        st.rerun()
                    except ValueError as error:
                        st.error(str(error))
            with register_tab:
                st.subheader("Create your account")
                st.caption("Create an account to start organizing your semester.")
                new_username = st.text_input("Choose Username", key="register_username")
                new_password = st.text_input("Choose Password", type="password", key="register_password")
                confirm_password = st.text_input("Confirm Password", type="password", key="register_confirm_password")
                if st.button("Create account", use_container_width=True):
                    if new_password != confirm_password:
                        st.error("Passwords do not match.")
                    else:
                        try:
                            register_user(new_username, new_password)
                            st.success("Account created! You can now log in.")
                        except ValueError as error:
                            st.error(str(error))
                        except Exception:
                            st.error("Could not create account. Please try another username.")

    st.markdown(
        """
        <div class="auth-benefits">
            <div class="auth-benefit"><span>01</span><b>Organize</b><small>Courses, assignments and exams in one place.</small></div>
            <div class="auth-benefit"><span>02</span><b>Prioritize</b><small>Understand deadlines and workload.</small></div>
            <div class="auth-benefit"><span>03</span><b>Improve</b><small>Track your academic progress.</small></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


if not st.session_state.token:
    # Hide the sidebar completely before authentication. Calling st.navigation
    # on every run also prevents Streamlit's automatic pages/ discovery from
    # exposing private workspace pages on the public landing screen.
    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"],
        [data-testid="stSidebarCollapsedControl"] {
            display: none !important;
        }
        .block-container {
            max-width: 1180px;
            padding-top: 2.2rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    page = st.navigation(
        [st.Page(show_auth, title="Welcome", icon="📚", default=True)],
        position="hidden",
    )
    page.run()
else:
    try:
        user = verify_token(st.session_state.token)
        st.session_state.user = user
    except Exception:
        st.session_state.token = None
        st.session_state.user = None
        st.rerun()

    # The complete workspace navigation is only registered after login.
    page = st.navigation(
        {
            "OVERVIEW": [
                st.Page("pages/1_Dashboard.py", title="Dashboard", icon="🏠", default=True),
            ],
            "ACADEMICS": [
                st.Page("pages/2_Courses.py", title="Courses", icon="📚"),
                st.Page("pages/3_Tasks.py", title="Tasks", icon="📝"),
            ],
            "PLANNING": [
                st.Page("pages/4_Study_Schedule.py", title="Study Schedule", icon="🗓️"),
                st.Page("pages/6_Availability.py", title="Availability", icon="⏱️"),
                st.Page("pages/7_Deadline_Conflicts.py", title="Deadline Conflicts", icon="⚠️"),
                st.Page("pages/8_Task_Dependencies.py", title="Task Dependencies", icon="🔗"),
            ],
            "INSIGHTS": [
                st.Page("pages/5_Analytics.py", title="Analytics", icon="📈"),
            ],
        },
        position="sidebar",
    )
    st.sidebar.markdown('<div class="sidebar-brand">📚 <b>Workload Planner</b><small>STUDENT WORKSPACE</small></div>', unsafe_allow_html=True)
    st.sidebar.markdown(
        f'<div class="sidebar-user"><span class="avatar">{str(user.get("username", "S"))[:1].upper()}</span><div><b>{user.get("username", "Student")}</b><small>Signed in</small></div></div>',
        unsafe_allow_html=True,
    )
    if st.sidebar.button("↪  Logout", use_container_width=True, key="logout_button"):
        st.session_state.token = None
        st.session_state.user = None
        st.rerun()
    page.run()
