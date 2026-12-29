from repositories.course_repository import create_course, get_courses, delete_course, update_course

def add_course(user_id, course_name, course_code):
    course_name = (course_name or "").strip()
    course_code = (course_code or "").strip().upper()

    if not course_name or not course_code:
        raise ValueError("Course name and course code are required.")

    if len(course_name) > 100 or len(course_code) > 20:
        raise ValueError("Course name or code is too long.")

    try:
        return create_course(user_id, course_name, course_code)
    except Exception as error:
        if "UNIQUE constraint failed" in str(error):
            raise ValueError("This course code already exists in your account.")
        raise

def list_courses(user_id):
    return get_courses(user_id)

def remove_course(user_id, course_id):
    if not delete_course(user_id, course_id):
        raise ValueError("Course not found.")
    return True



def edit_course(user_id, course_id, course_name, course_code):
    course_name = (course_name or "").strip()
    course_code = (course_code or "").strip().upper()

    if not course_name or not course_code:
        raise ValueError("Course name and course code are required.")

    if len(course_name) > 100 or len(course_code) > 20:
        raise ValueError("Course name or code is too long.")

    try:
        if not update_course(user_id, course_id, course_name, course_code):
            raise ValueError("Course not found or you are not allowed to edit it.")
        return True
    except ValueError:
        raise
    except Exception as error:
        if "UNIQUE constraint failed" in str(error):
            raise ValueError("This course code already exists in your account.")
        raise
