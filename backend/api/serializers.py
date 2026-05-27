from rest_framework import serializers


class LoginSerializer(serializers.Serializer):
    ROLE_CHOICES = ("student", "teacher", "admin")

    username = serializers.RegexField(
        r"^[A-Za-z0-9]{10}$",
        max_length=10,
        error_messages={"invalid": "Логин должен содержать 10 латинских символов/цифр."},
    )
    password = serializers.RegexField(
        r"^[A-Za-z0-9]{15}$",
        max_length=15,
        write_only=True,
        error_messages={
            "invalid": "Пароль должен состоять из латинских букв/цифр и иметь длину 15."
        },
    )
    role = serializers.ChoiceField(choices=ROLE_CHOICES, default="student")


def format_location(branch_address, room_number):
    address = (branch_address or "").strip()
    room = (room_number or "").strip()
    if address and room:
        return f"{address}, ауд. {room}"
    if address:
        return address
    if room:
        return f"Аудитория {room}"
    return "Адрес уточняется"


def serialize_course_row(row):
    return {
        "id": row["id_course"],
        "title": row["course_title"],
        "description": row.get("description"),
        "group_name": row.get("id_group_name"),
        "week_day": row.get("week_day"),
        "class_time": str(row["class_time"])[:5] if row.get("class_time") else None,
        "next_class_date": row["next_class_date"].isoformat()
        if row.get("next_class_date")
        else None,
        "next_class_time": str(row["next_class_time"])[:5]
        if row.get("next_class_time")
        else None,
        "location": format_location(row.get("branch_address"), row.get("room_number")),
        "progress_percent": float(row["progress_percent"])
        if row.get("progress_percent") is not None
        else 0,
    }


def serialize_schedule_row(row):
    return {
        "course_id": row["id_course"],
        "course_title": row["course_title"],
        "class_date": row["class_date"].isoformat(),
        "class_time": str(row["class_time"])[:5] if row.get("class_time") else None,
        "lesson_title": row["lesson_title"],
        "class_status": row["class_status"],
        "location": format_location(row.get("branch_address"), row.get("room_number")),
    }


def _full_name_from_row(row):
    parts = [row["last_name"], row["first_name"]]
    if row.get("middle_name"):
        parts.append(row["middle_name"])
    return " ".join(parts)


def serialize_teacher_group_row(row):
    return {
        "name": row["id_group_name"],
        "course_id": row["id_course"],
        "course_title": row["course_title"],
        "week_day": row.get("week_day"),
        "class_time": str(row["class_time"])[:5] if row.get("class_time") else None,
        "group_status": row.get("group_status"),
        "location": format_location(row.get("branch_address"), row.get("room_number")),
        "student_count": row.get("student_count", 0),
        "next_class_date": row["next_class_date"].isoformat()
        if row.get("next_class_date")
        else None,
        "next_class_time": str(row["next_class_time"])[:5]
        if row.get("next_class_time")
        else None,
    }


def serialize_group_student_row(row):
    return {
        "id": row["id_student"],
        "full_name": _full_name_from_row(row),
        "phone": row.get("phone"),
        "admission_date": row["admission_date"].isoformat()
        if row.get("admission_date")
        else None,
        "enrollment_date": row["enrollment_date"].isoformat()
        if row.get("enrollment_date")
        else None,
        "progress_percent": float(row["progress_percent"])
        if row.get("progress_percent") is not None
        else 0,
    }
