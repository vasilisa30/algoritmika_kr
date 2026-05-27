from django.db import connection

from api.password_utils import apply_password_to_record
from api.queries import _dictfetchall, _dictfetchone


def _search_clause(columns, search):
    if not search:
        return "", []
    pattern = f"%{search}%"
    parts = [f"{col} LIKE %s" for col in columns]
    return f" AND ({' OR '.join(parts)})", [pattern] * len(columns)


def _paginate(sql_base, count_sql, params, offset, page_size, order_by):
    sql = f"{sql_base} ORDER BY {order_by} OFFSET %s ROWS FETCH NEXT %s ROWS ONLY"
    with connection.cursor() as cursor:
        cursor.execute(count_sql, params)
        count = cursor.fetchone()[0]
        cursor.execute(sql, params + [offset, page_size])
        rows = _dictfetchall(cursor)
    return rows, count


# --- Lookups ---

def list_positions():
    sql = "SELECT id_position, title FROM position ORDER BY title"
    with connection.cursor() as cursor:
        cursor.execute(sql)
        return _dictfetchall(cursor)


def list_branches():
    sql = "SELECT id_branch_name, address FROM branch ORDER BY id_branch_name"
    with connection.cursor() as cursor:
        cursor.execute(sql)
        return _dictfetchall(cursor)


def list_course_statuses():
    sql = "SELECT id_course_status, status_name FROM course_status ORDER BY id_course_status"
    with connection.cursor() as cursor:
        cursor.execute(sql)
        return _dictfetchall(cursor)


def list_group_statuses():
    sql = "SELECT id_group_status, status_name FROM group_status ORDER BY id_group_status"
    with connection.cursor() as cursor:
        cursor.execute(sql)
        return _dictfetchall(cursor)


def list_teachers_dropdown():
    sql = """
        SELECT e.id_service_number, e.first_name, e.last_name, e.middle_name
        FROM employee e
        INNER JOIN position p ON e.id_position = p.id_position
        WHERE p.title = N'Преподаватель' AND e.termination_date IS NULL
        ORDER BY e.last_name, e.first_name
    """
    with connection.cursor() as cursor:
        cursor.execute(sql)
        return _dictfetchall(cursor)


def list_courses_dropdown():
    sql = "SELECT id_course, title FROM course ORDER BY title"
    with connection.cursor() as cursor:
        cursor.execute(sql)
        return _dictfetchall(cursor)


# --- Students ---

def list_students(search, offset, page_size):
    search_sql, search_params = _search_clause(
        ["s.last_name", "s.first_name", "s.middle_name", "RTRIM(s.username)", "s.phone"],
        search,
    )
    base = f"""
        FROM student s
        WHERE 1=1{search_sql}
    """
    count_sql = f"SELECT COUNT(*) {base}"
    data_sql = f"""
        SELECT s.id_student, RTRIM(s.username) AS username, s.password,
               s.first_name, s.last_name, s.middle_name,
               s.birth_date, s.gender, s.admission_date, s.phone
        {base}
    """
    return _paginate(data_sql, count_sql, search_params, offset, page_size, "s.id_student DESC")


def get_student(student_id):
    sql = """
        SELECT id_student, RTRIM(username) AS username, password,
               first_name, last_name, middle_name,
               birth_date, gender, admission_date, phone
        FROM student WHERE id_student = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [student_id])
        return _dictfetchone(cursor)


def create_student(data):
    apply_password_to_record(data)
    sql = """
        INSERT INTO student (username, password, first_name, last_name, middle_name,
                             birth_date, gender, admission_date, phone)
        OUTPUT INSERTED.id_student
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    with connection.cursor() as cursor:
        cursor.execute(
            sql,
            [
                data["username"],
                data["password"],
                data["first_name"],
                data["last_name"],
                data.get("middle_name"),
                data["birth_date"],
                data.get("gender"),
                data["admission_date"],
                data.get("phone"),
            ],
        )
        row = cursor.fetchone()
        return row[0] if row else None


def update_student(student_id, data):
    apply_password_to_record(data)
    fields = []
    params = []
    for key in (
        "username",
        "password",
        "first_name",
        "last_name",
        "middle_name",
        "birth_date",
        "gender",
        "admission_date",
        "phone",
    ):
        if key in data:
            fields.append(f"{key} = %s")
            params.append(data[key])
    if not fields:
        return False
    params.append(student_id)
    sql = f"UPDATE student SET {', '.join(fields)} WHERE id_student = %s"
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.rowcount > 0


def delete_student(student_id):
    sql = "DELETE FROM student WHERE id_student = %s"
    with connection.cursor() as cursor:
        cursor.execute(sql, [student_id])
        return cursor.rowcount > 0


# --- Teachers (employees) ---

def list_teachers(search, offset, page_size):
    search_sql, search_params = _search_clause(
        [
            "e.last_name",
            "e.first_name",
            "e.middle_name",
            "RTRIM(e.username)",
            "e.email",
            "e.phone",
        ],
        search,
    )
    base = f"""
        FROM employee e
        INNER JOIN position p ON e.id_position = p.id_position
        WHERE p.title = N'Преподаватель'{search_sql}
    """
    count_sql = f"SELECT COUNT(*) {base}"
    data_sql = f"""
        SELECT e.id_service_number, RTRIM(e.username) AS username, e.password,
               e.first_name, e.last_name, e.middle_name,
               e.inn, e.phone, e.email, e.birth_date, e.hire_date,
               e.termination_date, e.education, e.id_position, p.title AS position_title
        {base}
    """
    return _paginate(
        data_sql, count_sql, search_params, offset, page_size, "e.id_service_number DESC"
    )


def get_teacher(teacher_id):
    sql = """
        SELECT e.id_service_number, RTRIM(e.username) AS username, e.password,
               e.first_name, e.last_name, e.middle_name,
               e.inn, e.phone, e.email, e.birth_date, e.hire_date,
               e.termination_date, e.education, e.id_position, p.title AS position_title
        FROM employee e
        INNER JOIN position p ON e.id_position = p.id_position
        WHERE e.id_service_number = %s AND p.title = N'Преподаватель'
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [teacher_id])
        return _dictfetchone(cursor)


def get_teacher_position_id():
    sql = "SELECT id_position FROM position WHERE title = N'Преподаватель'"
    with connection.cursor() as cursor:
        cursor.execute(sql)
        row = cursor.fetchone()
        return row[0] if row else None


def create_teacher(data):
    apply_password_to_record(data)
    position_id = data.get("id_position") or get_teacher_position_id()
    sql = """
        INSERT INTO employee (username, password, first_name, last_name, middle_name,
                              inn, phone, email, birth_date, hire_date, education, id_position)
        OUTPUT INSERTED.id_service_number
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    with connection.cursor() as cursor:
        cursor.execute(
            sql,
            [
                data["username"],
                data["password"],
                data["first_name"],
                data["last_name"],
                data.get("middle_name"),
                data["inn"],
                data["phone"],
                data["email"],
                data["birth_date"],
                data["hire_date"],
                data.get("education"),
                position_id,
            ],
        )
        row = cursor.fetchone()
        return row[0] if row else None


def update_teacher(teacher_id, data):
    apply_password_to_record(data)
    fields = []
    params = []
    for key in (
        "username",
        "password",
        "first_name",
        "last_name",
        "middle_name",
        "inn",
        "phone",
        "email",
        "birth_date",
        "hire_date",
        "termination_date",
        "education",
        "id_position",
    ):
        if key in data:
            fields.append(f"{key} = %s")
            params.append(data[key])
    if not fields:
        return False
    params.append(teacher_id)
    sql = f"""
        UPDATE employee SET {', '.join(fields)}
        WHERE id_service_number = %s
          AND id_position = (SELECT id_position FROM position WHERE title = N'Преподаватель')
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.rowcount > 0


def delete_teacher(teacher_id):
    sql = """
        DELETE FROM employee
        WHERE id_service_number = %s
          AND id_position = (SELECT id_position FROM position WHERE title = N'Преподаватель')
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [teacher_id])
        return cursor.rowcount > 0


def student_username_exists(username: str, exclude_id: int | None = None) -> bool:
    sql = """
        SELECT id_student
        FROM student
        WHERE RTRIM(username) = %s
    """
    params = [username.strip()]
    if exclude_id is not None:
        sql += " AND id_student <> %s"
        params.append(exclude_id)
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchone() is not None


def teacher_username_exists(username: str, exclude_id: int | None = None) -> bool:
    sql = """
        SELECT e.id_service_number
        FROM employee e
        INNER JOIN position p ON e.id_position = p.id_position
        WHERE RTRIM(e.username) = %s
          AND p.title = N'Преподаватель'
    """
    params = [username.strip()]
    if exclude_id is not None:
        sql += " AND e.id_service_number <> %s"
        params.append(exclude_id)
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchone() is not None


# --- Courses ---

def list_courses(search, offset, page_size):
    search_sql, search_params = _search_clause(["c.title", "c.description"], search)
    base = f"""
        FROM course c
        INNER JOIN course_status cs ON c.id_course_status = cs.id_course_status
        WHERE 1=1{search_sql}
    """
    count_sql = f"SELECT COUNT(*) {base}"
    data_sql = f"""
        SELECT c.id_course, c.title, c.description, c.age_group, c.difficulty,
               c.id_course_status, cs.status_name AS course_status
        {base}
    """
    return _paginate(data_sql, count_sql, search_params, offset, page_size, "c.id_course DESC")


def get_course(course_id):
    sql = """
        SELECT c.id_course, c.title, c.description, c.age_group, c.difficulty,
               c.id_course_status, cs.status_name AS course_status
        FROM course c
        INNER JOIN course_status cs ON c.id_course_status = cs.id_course_status
        WHERE c.id_course = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [course_id])
        return _dictfetchone(cursor)


def create_course(data):
    sql = """
        INSERT INTO course (title, description, age_group, difficulty, id_course_status)
        OUTPUT INSERTED.id_course
        VALUES (%s, %s, %s, %s, %s)
    """
    with connection.cursor() as cursor:
        cursor.execute(
            sql,
            [
                data["title"],
                data.get("description"),
                data.get("age_group"),
                data.get("difficulty"),
                data["id_course_status"],
            ],
        )
        row = cursor.fetchone()
        return row[0] if row else None


def update_course(course_id, data):
    fields = []
    params = []
    for key in ("title", "description", "age_group", "difficulty", "id_course_status"):
        if key in data:
            fields.append(f"{key} = %s")
            params.append(data[key])
    if not fields:
        return False
    params.append(course_id)
    sql = f"UPDATE course SET {', '.join(fields)} WHERE id_course = %s"
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.rowcount > 0


def delete_course(course_id):
    sql = "DELETE FROM course WHERE id_course = %s"
    with connection.cursor() as cursor:
        cursor.execute(sql, [course_id])
        return cursor.rowcount > 0


# --- Groups ---

def list_groups(search, offset, page_size):
    search_sql, search_params = _search_clause(
        ["cg.id_group_name", "c.title"], search
    )
    base = f"""
        FROM class_group cg
        INNER JOIN course c ON cg.id_course = c.id_course
        INNER JOIN group_status gs ON cg.id_group_status = gs.id_group_status
        LEFT JOIN employee e ON cg.id_service_number = e.id_service_number
        LEFT JOIN branch b ON cg.id_branch_name = b.id_branch_name
        WHERE 1=1{search_sql}
    """
    count_sql = f"SELECT COUNT(*) {base}"
    data_sql = f"""
        SELECT cg.id_group_name, cg.week_day, cg.class_time, cg.frequency, cg.max_students,
               cg.id_course, c.title AS course_title,
               cg.id_service_number,
               e.last_name AS teacher_last_name, e.first_name AS teacher_first_name,
               cg.id_room_number, cg.id_branch_name, b.address AS branch_address,
               cg.id_group_status, gs.status_name AS group_status,
               (SELECT COUNT(*) FROM enrollment en WHERE en.id_group_name = cg.id_group_name) AS student_count
        {base}
    """
    return _paginate(
        data_sql, count_sql, search_params, offset, page_size, "cg.id_group_name"
    )


def get_group(group_name):
    sql = """
        SELECT cg.id_group_name, cg.week_day, cg.class_time, cg.frequency, cg.max_students,
               cg.id_course, c.title AS course_title,
               cg.id_service_number,
               e.last_name AS teacher_last_name, e.first_name AS teacher_first_name,
               cg.id_room_number, cg.id_branch_name,
               cg.id_group_status, gs.status_name AS group_status
        FROM class_group cg
        INNER JOIN course c ON cg.id_course = c.id_course
        INNER JOIN group_status gs ON cg.id_group_status = gs.id_group_status
        LEFT JOIN employee e ON cg.id_service_number = e.id_service_number
        WHERE cg.id_group_name = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [group_name])
        return _dictfetchone(cursor)


def create_group(data):
    sql = """
        INSERT INTO class_group (id_group_name, week_day, class_time, frequency, max_students,
                                 id_course, id_service_number, id_room_number, id_branch_name,
                                 id_group_status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    with connection.cursor() as cursor:
        cursor.execute(
            sql,
            [
                data["id_group_name"],
                data.get("week_day"),
                data.get("class_time"),
                data.get("frequency"),
                data.get("max_students"),
                data["id_course"],
                data.get("id_service_number"),
                data.get("id_room_number"),
                data.get("id_branch_name"),
                data["id_group_status"],
            ],
        )
        return data["id_group_name"]


def update_group(group_name, data):
    fields = []
    params = []
    for key in (
        "week_day",
        "class_time",
        "frequency",
        "max_students",
        "id_course",
        "id_service_number",
        "id_room_number",
        "id_branch_name",
        "id_group_status",
    ):
        if key in data:
            fields.append(f"{key} = %s")
            params.append(data[key])
    if not fields:
        return False
    params.append(group_name)
    sql = f"UPDATE class_group SET {', '.join(fields)} WHERE id_group_name = %s"
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.rowcount > 0


def delete_group(group_name):
    sql = "DELETE FROM class_group WHERE id_group_name = %s"
    with connection.cursor() as cursor:
        cursor.execute(sql, [group_name])
        return cursor.rowcount > 0


# --- Enrollments ---

def list_enrollments(search, offset, page_size):
    search_sql, search_params = _search_clause(
        [
            "s.last_name",
            "s.first_name",
            "e.id_group_name",
            "RTRIM(s.username)",
        ],
        search,
    )
    base = f"""
        FROM enrollment en
        INNER JOIN student s ON en.id_student = s.id_student
        INNER JOIN class_group cg ON en.id_group_name = cg.id_group_name
        INNER JOIN course c ON cg.id_course = c.id_course
        WHERE 1=1{search_sql}
    """
    count_sql = f"SELECT COUNT(*) {base}"
    data_sql = f"""
        SELECT en.id_enrollment, en.enrollment_date, en.id_student, en.id_group_name,
               s.last_name, s.first_name, s.middle_name, RTRIM(s.username) AS username,
               c.id_course, c.title AS course_title
        {base}
    """
    return _paginate(
        data_sql, count_sql, search_params, offset, page_size, "en.id_enrollment DESC"
    )


def create_enrollment(data):
    sql = """
        INSERT INTO enrollment (id_student, id_group_name, enrollment_date)
        OUTPUT INSERTED.id_enrollment
        VALUES (%s, %s, %s)
    """
    with connection.cursor() as cursor:
        cursor.execute(
            sql,
            [
                data["id_student"],
                data["id_group_name"],
                data.get("enrollment_date"),
            ],
        )
        row = cursor.fetchone()
        return row[0] if row else None


def delete_enrollment(enrollment_id):
    sql = "DELETE FROM enrollment WHERE id_enrollment = %s"
    with connection.cursor() as cursor:
        cursor.execute(sql, [enrollment_id])
        return cursor.rowcount > 0
