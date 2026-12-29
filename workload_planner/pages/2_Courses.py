import streamlit as st
from utils.theme import load_theme
from services.auth_service import verify_token
from services.course_service import add_course, list_courses, remove_course, edit_course



load_theme()

st.title("Course Management")
st.caption("Add and manage your academic courses.")

if not st.session_state.get("token"):
    st.warning("Please login first.")
    st.stop()

try:
    user = verify_token(st.session_state.token)
    user_id = user["user_id"]
except Exception:
    st.error("Your session has expired. Please return to the login page.")
    st.stop()

st.subheader("Add New Course")

with st.form("add_course_form"):
    course_name = st.text_input("Course Name", placeholder="e.g. Introduction to Software Engineering")
    course_code = st.text_input("Course Code", placeholder="e.g. CSC3109")
    submitted = st.form_submit_button("Add Course", use_container_width=True)

    if submitted:
        try:
            add_course(user_id, course_name, course_code)
            st.success("Course added successfully!")
            st.rerun()
        except ValueError as error:
            st.error(str(error))
        except Exception:
            st.error("Could not add course. Please try again.")

st.divider()
st.subheader("My Courses")

try:
    courses = list_courses(user_id)

    if not courses:
        st.info("No courses added yet. Add your first course above.")
    else:
        st.write(f"Total Courses: **{len(courses)}**")

        for course in courses:
            course_id = course["course_id"]

            with st.container(border=True):
                col1, col2, col3 = st.columns([3, 2, 1])

                with col1:
                    st.write(f"**{course['course_name']}**")

                with col2:
                    st.write(f"Code: `{course['course_code']}`")

                with col3:
                    if st.button("Delete", key=f"delete_{course_id}"):
                        try:
                            remove_course(user_id, course_id)
                            st.success("Course deleted.")
                            st.rerun()
                        except ValueError as error:
                            st.error(str(error))
                        except Exception:
                            st.error("This course cannot be deleted because it may contain tasks.")

                with st.expander(f"Edit {course['course_code']}"):
                    with st.form(f"edit_course_form_{course_id}"):
                        new_name = st.text_input(
                            "Course Name",
                            value=course["course_name"],
                            key=f"edit_name_{course_id}"
                        )
                        new_code = st.text_input(
                            "Course Code",
                            value=course["course_code"],
                            key=f"edit_code_{course_id}"
                        )

                        update_submitted = st.form_submit_button("Save Changes")

                        if update_submitted:
                            try:
                                edit_course(user_id, course_id, new_name, new_code)
                                st.success("Course updated successfully!")
                                st.rerun()
                            except ValueError as error:
                                st.error(str(error))
                            except Exception:
                                st.error("Could not update course. Please try again.")

except Exception:
    st.error("Unable to load courses.")


