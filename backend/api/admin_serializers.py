def _full_name(row):
    parts = [row["last_name"], row["first_name"]]
    if row.get("middle_name"):
        parts.append(row["middle_name"])
    return " ".join(parts)


from api.password_utils import password_for_admin


def serialize_student_row(row, include_password=True):
    data = {
        "id": row["id_student"],
        "username": (row.get("username") or "").strip(),
        "first_name": row["first_name"],
        "last_name": row["last_name"],
        "middle_name": row.get("middle_name"),
        "full_name": _full_name(row),
        "birth_date": row["birth_date"].isoformat() if row.get("birth_date") else None,
        "gender": row.get("gender"),
        "admission_date": row["admission_date"].isoformat()
        if row.get("admission_date")
        else None,
        "phone": row.get("phone"),
    }
    if include_password:
        data["password"] = password_for_admin(row.get("password"))
    return data


def serialize_teacher_row(row, include_password=True):
    data = {
        "id": row["id_service_number"],
        "username": (row.get("username") or "").strip(),
        "first_name": row["first_name"],
        "last_name": row["last_name"],
        "middle_name": row.get("middle_name"),
        "full_name": _full_name(row),
        "inn": row.get("inn"),
        "phone": row.get("phone"),
        "email": row.get("email"),
        "birth_date": row["birth_date"].isoformat() if row.get("birth_date") else None,
        "hire_date": row["hire_date"].isoformat() if row.get("hire_date") else None,
        "termination_date": row["termination_date"].isoformat()
        if row.get("termination_date")
        else None,
        "education": row.get("education"),
        "id_position": row.get("id_position"),
        "position_title": row.get("position_title"),
    }
    if include_password:
        data["password"] = password_for_admin(row.get("password"))
    return data


def serialize_course_row(row):
    return {
        "id": row["id_course"],
        "title": row["title"],
        "description": row.get("description"),
        "age_group": row.get("age_group"),
        "difficulty": row.get("difficulty"),
        "id_course_status": row["id_course_status"],
        "course_status": row.get("course_status"),
    }


def serialize_group_row(row):
    teacher_name = None
    if row.get("teacher_last_name"):
        teacher_name = _full_name(
            {
                "last_name": row["teacher_last_name"],
                "first_name": row["teacher_first_name"],
                "middle_name": None,
            }
        )
    return {
        "name": row["id_group_name"],
        "week_day": row.get("week_day"),
        "class_time": str(row["class_time"])[:5] if row.get("class_time") else None,
        "frequency": row.get("frequency"),
        "max_students": row.get("max_students"),
        "course_id": row["id_course"],
        "course_title": row.get("course_title"),
        "teacher_id": row.get("id_service_number"),
        "teacher_name": teacher_name,
        "room_number": (row.get("id_room_number") or "").strip() or None,
        "branch_name": row.get("id_branch_name"),
        "branch_address": row.get("branch_address"),
        "group_status_id": row["id_group_status"],
        "group_status": row.get("group_status"),
        "student_count": row.get("student_count", 0),
    }


def serialize_enrollment_row(row):
    return {
        "id": row["id_enrollment"],
        "enrollment_date": row["enrollment_date"].isoformat()
        if row.get("enrollment_date")
        else None,
        "student_id": row["id_student"],
        "student_name": _full_name(row),
        "student_username": (row.get("username") or "").strip(),
        "group_name": row["id_group_name"],
        "course_id": row["id_course"],
        "course_title": row.get("course_title"),
    }
