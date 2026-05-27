import json
import secrets

from django.db import connection

from api.password_utils import verify_stored_password


def _dictfetchall(cursor):
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def _dictfetchone(cursor):
    rows = _dictfetchall(cursor)
    return rows[0] if rows else None


def _col_exists(cursor, table: str, column: str) -> bool:
    """
    MSSQL: безопасная проверка существования колонки.
    table: например 'dbo.assignment_result_student'
    """
    cursor.execute("SELECT COL_LENGTH(%s, %s)", [table, column])
    row = cursor.fetchone()
    return row is not None and row[0] is not None


def ensure_assignment_message_columns() -> None:
    """
    Делает фичу устойчивой: если миграции не применили, добавим колонки на лету,
    чтобы не ловить 500 при сохранении/чтении.
    """
    with connection.cursor() as cursor:
        # assignment_result_student
        if not _col_exists(cursor, "dbo.assignment_result_student", "saved_at"):
            cursor.execute(
                "ALTER TABLE dbo.assignment_result_student ADD saved_at DATETIME2 NULL"
            )
        if not _col_exists(cursor, "dbo.assignment_result_student", "viewed_by_teacher_at"):
            cursor.execute(
                "ALTER TABLE dbo.assignment_result_student ADD viewed_by_teacher_at DATETIME2 NULL"
            )

        # assignment_result
        if not _col_exists(cursor, "dbo.assignment_result", "comment_updated_at"):
            cursor.execute(
                "ALTER TABLE dbo.assignment_result ADD comment_updated_at DATETIME2 NULL"
            )
        if not _col_exists(cursor, "dbo.assignment_result", "comment_viewed_by_student_at"):
            cursor.execute(
                "ALTER TABLE dbo.assignment_result ADD comment_viewed_by_student_at DATETIME2 NULL"
            )


def ensure_session_and_audit_tables() -> None:
    """
    Создаёт таблицы user_session и audit_log при отсутствии.
    Это нужно, чтобы включить таймаут сессии и логирование без ручных миграций.
    """
    with connection.cursor() as cursor:
        cursor.execute(
            """
            IF OBJECT_ID(N'dbo.user_session', N'U') IS NULL
            BEGIN
                CREATE TABLE dbo.user_session (
                    id_user_session INT IDENTITY(1,1) PRIMARY KEY,
                    token NVARCHAR(64) NOT NULL UNIQUE,
                    role NVARCHAR(20) NOT NULL,
                    user_id INT NOT NULL,
                    ip_address NVARCHAR(64) NULL,
                    user_agent NVARCHAR(255) NULL,
                    is_active BIT NOT NULL DEFAULT 1,
                    last_activity_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
                    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
                );
            END
            """
        )
        cursor.execute(
            """
            IF OBJECT_ID(N'dbo.audit_log', N'U') IS NULL
            BEGIN
                CREATE TABLE dbo.audit_log (
                    id_audit_log INT IDENTITY(1,1) PRIMARY KEY,
                    level NVARCHAR(16) NOT NULL,
                    action NVARCHAR(120) NOT NULL,
                    role NVARCHAR(20) NULL,
                    user_id INT NULL,
                    details NVARCHAR(MAX) NULL,
                    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
                );
            END
            """
        )


def create_audit_log(level: str, action: str, role=None, user_id=None, details=None) -> None:
    try:
        ensure_session_and_audit_tables()
        payload = json.dumps(details, ensure_ascii=False) if details is not None else None
        sql = """
            INSERT INTO audit_log (level, action, role, user_id, details)
            VALUES (%s, %s, %s, %s, %s)
        """
        with connection.cursor() as cursor:
            cursor.execute(sql, [level, action, role, user_id, payload])
    except Exception:
        # логирование не должно ломать API
        return


def create_user_session(role: str, user_id: int, ip_address: str | None, user_agent: str | None) -> str:
    ensure_session_and_audit_tables()
    token = secrets.token_hex(24)
    sql = """
        INSERT INTO user_session (token, role, user_id, ip_address, user_agent, is_active, last_activity_at)
        VALUES (%s, %s, %s, %s, %s, 1, SYSUTCDATETIME())
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [token, role, user_id, ip_address, (user_agent or "")[:255]])
    return token


def get_active_user_session(token: str):
    ensure_session_and_audit_tables()
    sql = """
        SELECT token, role, user_id, is_active, last_activity_at
        FROM user_session
        WHERE token = %s
          AND is_active = 1
          AND last_activity_at >= DATEADD(minute, -30, SYSUTCDATETIME())
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [token])
        return _dictfetchone(cursor)


def touch_user_session(token: str) -> None:
    try:
        ensure_session_and_audit_tables()
        sql = """
            UPDATE user_session
            SET last_activity_at = SYSUTCDATETIME()
            WHERE token = %s AND is_active = 1
        """
        with connection.cursor() as cursor:
            cursor.execute(sql, [token])
    except Exception:
        return


def invalidate_user_session(token: str) -> None:
    try:
        ensure_session_and_audit_tables()
        sql = "UPDATE user_session SET is_active = 0 WHERE token = %s"
        with connection.cursor() as cursor:
            cursor.execute(sql, [token])
    except Exception:
        return


def get_teacher_schedule_all_groups(teacher_id: int):
    sql = """
        SELECT TOP 200
            cl.id_class,
            cg.id_group_name,
            c.id_course,
            c.title AS course_title,
            l.title AS lesson_title,
            cl.class_date,
            cl.class_time,
            cs.status_name AS class_status,
            b.address AS branch_address,
            RTRIM(cg.id_room_number) AS room_number
        FROM class cl
        INNER JOIN class_group cg ON cl.id_group_name = cg.id_group_name
        INNER JOIN course c ON cg.id_course = c.id_course
        INNER JOIN lesson l ON cl.id_lesson = l.id_lesson
        INNER JOIN class_status cs ON cl.id_class_status = cs.id_class_status
        LEFT JOIN branch b ON cg.id_branch_name = b.id_branch_name
        WHERE cg.id_service_number = %s
        ORDER BY cl.class_date DESC, cl.class_time DESC
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [teacher_id])
        return _dictfetchall(cursor)


def get_group_analytics(teacher_id: int, group_name: str):
    attendance_sql = """
        SELECT
            COUNT(*) AS total_classes,
            SUM(CASE WHEN a.id_attendance_status = 1 THEN 1 ELSE 0 END) AS present_count
        FROM attendance a
        INNER JOIN class cl ON a.id_class = cl.id_class
        INNER JOIN class_group cg ON cl.id_group_name = cg.id_group_name
        WHERE cg.id_group_name = %s AND cg.id_service_number = %s
    """
    homework_sql = """
        SELECT
            COUNT(*) AS total_assignments,
            SUM(CASE
                WHEN sub.id_assignment_result_student IS NOT NULL
                 AND (ISNULL(LTRIM(RTRIM(sub.[text])), '') <> '' OR sub.files IS NOT NULL)
                THEN 1 ELSE 0 END) AS done_assignments
        FROM assignment a
        INNER JOIN lesson l ON a.id_lesson = l.id_lesson
        INNER JOIN module m ON l.id_module = m.id_module
        INNER JOIN class_group cg ON cg.id_course = m.id_course
        INNER JOIN enrollment e ON e.id_group_name = cg.id_group_name
        LEFT JOIN assignment_result_student sub
            ON sub.id_assignment = a.id_assignment
           AND sub.id_student = e.id_student
        WHERE cg.id_group_name = %s AND cg.id_service_number = %s
    """
    lagging_sql = """
        SELECT TOP 10
            s.id_student,
            s.last_name,
            s.first_name,
            s.middle_name,
            CAST(ISNULL(pr.progress_percent, 0) AS FLOAT) AS progress_percent
        FROM enrollment e
        INNER JOIN class_group cg ON e.id_group_name = cg.id_group_name
        INNER JOIN student s ON e.id_student = s.id_student
        LEFT JOIN (
            SELECT
                e2.id_student,
                CAST(
                    (SUM(CASE
                        WHEN sub.id_assignment_result_student IS NOT NULL
                         AND (ISNULL(LTRIM(RTRIM(sub.[text])), '') <> '' OR sub.files IS NOT NULL)
                        THEN 1 ELSE 0 END) * 100.0) / NULLIF(COUNT(a.id_assignment), 0)
                    AS DECIMAL(5,2)
                ) AS progress_percent
            FROM enrollment e2
            INNER JOIN class_group cg2 ON e2.id_group_name = cg2.id_group_name
            INNER JOIN module m ON m.id_course = cg2.id_course
            INNER JOIN lesson l ON l.id_module = m.id_module
            INNER JOIN assignment a ON a.id_lesson = l.id_lesson
            LEFT JOIN assignment_result_student sub
                ON sub.id_assignment = a.id_assignment
               AND sub.id_student = e2.id_student
            WHERE cg2.id_group_name = %s AND cg2.id_service_number = %s
            GROUP BY e2.id_student
        ) pr ON pr.id_student = s.id_student
        WHERE cg.id_group_name = %s AND cg.id_service_number = %s
        ORDER BY ISNULL(pr.progress_percent, 0) ASC, s.last_name, s.first_name
    """
    with connection.cursor() as cursor:
        cursor.execute(attendance_sql, [group_name, teacher_id])
        attendance = _dictfetchone(cursor) or {}
        cursor.execute(homework_sql, [group_name, teacher_id])
        homework = _dictfetchone(cursor) or {}
        cursor.execute(lagging_sql, [group_name, teacher_id, group_name, teacher_id])
        lagging = _dictfetchall(cursor)
    return attendance, homework, lagging

def get_student_by_credentials(username: str, password: str):
    sql = """
        SELECT id_student, username, first_name, last_name, middle_name, password
        FROM student
        WHERE RTRIM(username) = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [username.strip()])
        row = _dictfetchone(cursor)
    if not row or not verify_stored_password(password, row.get("password")):
        return None
    return {
        "id_student": row["id_student"],
        "username": row["username"],
        "first_name": row["first_name"],
        "last_name": row["last_name"],
        "middle_name": row["middle_name"],
    }


def get_student_profile(student_id: int):
    sql = """
        SELECT id_student, username, first_name, last_name, middle_name,
               birth_date, admission_date, phone
        FROM student
        WHERE id_student = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [student_id])
        return _dictfetchone(cursor)


def get_student_courses(student_id: int):
    sql = """
        SELECT DISTINCT
            c.id_course,
            c.title AS course_title,
            c.description,
            cg.id_group_name,
            cg.week_day,
            cg.class_time,
            ISNULL(b.address, N'') AS branch_address,
            RTRIM(ISNULL(cg.id_room_number, N'')) AS room_number,
            next_class.next_class_date,
            next_class.next_class_time,
            progress.progress_percent
        FROM enrollment e
        INNER JOIN class_group cg ON e.id_group_name = cg.id_group_name
        INNER JOIN course c ON cg.id_course = c.id_course
        LEFT JOIN branch b ON cg.id_branch_name = b.id_branch_name
        OUTER APPLY (
            SELECT TOP 1
                cl.class_date AS next_class_date,
                cl.class_time AS next_class_time
            FROM class cl
            WHERE cl.id_group_name = cg.id_group_name
              AND cl.class_date >= CAST(GETDATE() AS DATE)
            ORDER BY cl.class_date, cl.class_time
        ) next_class
        OUTER APPLY (
            SELECT CAST(
                CASE
                    WHEN total_assignments = 0 THEN 0
                    ELSE completed_assignments * 100.0 / total_assignments
                END AS DECIMAL(5, 1)
            ) AS progress_percent
            FROM (
                SELECT
                    COUNT(DISTINCT a.id_assignment) AS total_assignments,
                    COUNT(DISTINCT CASE
                        WHEN ar.id_assignment_result IS NOT NULL THEN a.id_assignment
                    END) AS completed_assignments
                FROM module m
                INNER JOIN lesson l ON l.id_module = m.id_module
                INNER JOIN assignment a ON a.id_lesson = l.id_lesson
                LEFT JOIN assignment_result ar
                    ON ar.id_assignment = a.id_assignment
                   AND ar.id_student = e.id_student
                WHERE m.id_course = c.id_course
            ) progress_data
        ) progress
        WHERE e.id_student = %s
        ORDER BY c.title
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [student_id])
        return _dictfetchall(cursor)


def get_student_schedule(student_id: int):
    sql = """
        SELECT
            course.id_course,
            course.title AS course_title,
            cl.class_date,
            cl.class_time,
            l.title AS lesson_title,
            cs.status_name AS class_status,
            ISNULL(b.address, N'') AS branch_address,
            RTRIM(ISNULL(cg.id_room_number, N'')) AS room_number
        FROM enrollment e
        INNER JOIN class_group cg ON e.id_group_name = cg.id_group_name
        INNER JOIN course ON cg.id_course = course.id_course
        INNER JOIN class cl ON cl.id_group_name = cg.id_group_name
        INNER JOIN lesson l ON cl.id_lesson = l.id_lesson
        INNER JOIN class_status cs ON cl.id_class_status = cs.id_class_status
        LEFT JOIN branch b ON cg.id_branch_name = b.id_branch_name
        WHERE e.id_student = %s
          AND cl.class_date >= CAST(GETDATE() AS DATE)
        ORDER BY cl.class_date, cl.class_time
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [student_id])
        return _dictfetchall(cursor)


def get_course_detail(student_id: int, course_id: int):
    sql = """
        SELECT TOP 1
            c.id_course,
            c.title,
            c.description
        FROM course c
        INNER JOIN class_group cg ON cg.id_course = c.id_course
        INNER JOIN enrollment e ON e.id_group_name = cg.id_group_name
        WHERE c.id_course = %s AND e.id_student = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [course_id, student_id])
        return _dictfetchone(cursor)


def get_course_modules_by_course(course_id: int):
    sql = """
        SELECT id_module, title, goal
        FROM module
        WHERE id_course = %s
        ORDER BY id_module
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [course_id])
        return _dictfetchall(cursor)


def get_course_lessons_by_course(course_id: int):
    sql = """
        SELECT l.id_lesson, l.id_module, l.title, l.description, l.homework, l.files
        FROM lesson l
        INNER JOIN module m ON l.id_module = m.id_module
        WHERE m.id_course = %s
        ORDER BY l.id_module, l.id_lesson
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [course_id])
        return _dictfetchall(cursor)


def get_course_modules(student_id: int, course_id: int):
    sql = """
        SELECT DISTINCT
            m.id_module,
            m.title,
            m.goal
        FROM module m
        INNER JOIN course c ON m.id_course = c.id_course
        INNER JOIN class_group cg ON cg.id_course = c.id_course
        INNER JOIN enrollment e ON e.id_group_name = cg.id_group_name
        WHERE m.id_course = %s AND e.id_student = %s
        ORDER BY m.id_module
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [course_id, student_id])
        return _dictfetchall(cursor)


def get_course_lessons(student_id: int, course_id: int):
    sql = """
        SELECT DISTINCT
            l.id_lesson,
            l.id_module,
            l.title,
            l.description,
            l.homework,
            l.files
        FROM lesson l
        INNER JOIN module m ON l.id_module = m.id_module
        INNER JOIN class_group cg ON cg.id_course = m.id_course
        INNER JOIN enrollment e ON e.id_group_name = cg.id_group_name
        WHERE m.id_course = %s AND e.id_student = %s
        ORDER BY l.id_module, l.id_lesson
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [course_id, student_id])
        return _dictfetchall(cursor)


ADMIN_POSITIONS = ("Администратор школы", "Администратор филиала")


def get_admin_by_credentials(username: str, password: str):
    placeholders = ", ".join(["%s"] * len(ADMIN_POSITIONS))
    sql = f"""
        SELECT e.id_service_number, e.username, e.first_name, e.last_name, e.middle_name,
               e.password, p.title AS position_title
        FROM employee e
        INNER JOIN position p ON e.id_position = p.id_position
        WHERE RTRIM(e.username) = %s
          AND p.title IN ({placeholders})
          AND e.termination_date IS NULL
    """
    params = [username.strip(), *ADMIN_POSITIONS]
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        row = _dictfetchone(cursor)
    if not row or not verify_stored_password(password, row.get("password")):
        return None
    return {
        "id_service_number": row["id_service_number"],
        "username": row["username"],
        "first_name": row["first_name"],
        "last_name": row["last_name"],
        "middle_name": row["middle_name"],
        "position_title": row["position_title"],
    }


def get_admin_profile(admin_id: int):
    placeholders = ", ".join(["%s"] * len(ADMIN_POSITIONS))
    sql = f"""
        SELECT e.id_service_number, e.username, e.first_name, e.last_name, e.middle_name,
               e.phone, e.email, p.title AS position_title
        FROM employee e
        INNER JOIN position p ON e.id_position = p.id_position
        WHERE e.id_service_number = %s AND p.title IN ({placeholders})
    """
    params = [admin_id, *ADMIN_POSITIONS]
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        return _dictfetchone(cursor)


def get_teacher_by_credentials(username: str, password: str):
    sql = """
        SELECT e.id_service_number, e.username, e.first_name, e.last_name, e.middle_name,
               e.password
        FROM employee e
        INNER JOIN position p ON e.id_position = p.id_position
        WHERE RTRIM(e.username) = %s
          AND p.title = N'Преподаватель'
          AND e.termination_date IS NULL
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [username.strip()])
        row = _dictfetchone(cursor)
    if not row or not verify_stored_password(password, row.get("password")):
        return None
    return {
        "id_service_number": row["id_service_number"],
        "username": row["username"],
        "first_name": row["first_name"],
        "last_name": row["last_name"],
        "middle_name": row["middle_name"],
    }


def get_teacher_profile(teacher_id: int):
    sql = """
        SELECT e.id_service_number, e.username, e.first_name, e.last_name, e.middle_name,
               e.phone, e.email, e.birth_date, e.hire_date
        FROM employee e
        INNER JOIN position p ON e.id_position = p.id_position
        WHERE e.id_service_number = %s AND p.title = N'Преподаватель'
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [teacher_id])
        return _dictfetchone(cursor)


def get_teacher_groups(teacher_id: int):
    sql = """
        SELECT
            cg.id_group_name,
            c.id_course,
            c.title AS course_title,
            cg.week_day,
            cg.class_time,
            gs.status_name AS group_status,
            ISNULL(b.address, N'') AS branch_address,
            RTRIM(ISNULL(cg.id_room_number, N'')) AS room_number,
            (SELECT COUNT(*) FROM enrollment e WHERE e.id_group_name = cg.id_group_name) AS student_count,
            next_class.next_class_date,
            next_class.next_class_time
        FROM class_group cg
        INNER JOIN course c ON cg.id_course = c.id_course
        INNER JOIN group_status gs ON cg.id_group_status = gs.id_group_status
        LEFT JOIN branch b ON cg.id_branch_name = b.id_branch_name
        OUTER APPLY (
            SELECT TOP 1
                cl.class_date AS next_class_date,
                cl.class_time AS next_class_time
            FROM class cl
            WHERE cl.id_group_name = cg.id_group_name
              AND cl.class_date >= CAST(GETDATE() AS DATE)
            ORDER BY cl.class_date, cl.class_time
        ) next_class
        WHERE cg.id_service_number = %s
        ORDER BY c.title, cg.id_group_name
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [teacher_id])
        return _dictfetchall(cursor)


def teacher_has_course(teacher_id: int, course_id: int):
    sql = """
        SELECT 1
        FROM class_group cg
        WHERE cg.id_course = %s AND cg.id_service_number = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [course_id, teacher_id])
        return _dictfetchone(cursor) is not None


def get_teacher_course_detail(teacher_id: int, course_id: int):
    sql = """
        SELECT TOP 1 c.id_course, c.title, c.description
        FROM course c
        INNER JOIN class_group cg ON cg.id_course = c.id_course
        WHERE c.id_course = %s AND cg.id_service_number = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [course_id, teacher_id])
        return _dictfetchone(cursor)


def teacher_owns_group(teacher_id: int, group_name: str):
    sql = """
        SELECT 1
        FROM class_group
        WHERE id_group_name = %s AND id_service_number = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [group_name, teacher_id])
        return _dictfetchone(cursor) is not None


def get_group_students(teacher_id: int, group_name: str):
    sql = """
        SELECT
            s.id_student,
            s.first_name,
            s.last_name,
            s.middle_name,
            s.phone,
            s.admission_date,
            e.enrollment_date,
            progress.progress_percent
        FROM enrollment e
        INNER JOIN student s ON e.id_student = s.id_student
        INNER JOIN class_group cg ON e.id_group_name = cg.id_group_name
        OUTER APPLY (
            SELECT CAST(
                CASE
                    WHEN total_assignments = 0 THEN 0
                    ELSE completed_assignments * 100.0 / total_assignments
                END AS DECIMAL(5, 1)
            ) AS progress_percent
            FROM (
                SELECT
                    COUNT(DISTINCT a.id_assignment) AS total_assignments,
                    COUNT(DISTINCT CASE
                        WHEN ar.id_assignment_result IS NOT NULL THEN a.id_assignment
                    END) AS completed_assignments
                FROM class_group cg2
                INNER JOIN course c ON cg2.id_course = c.id_course
                INNER JOIN module m ON m.id_course = c.id_course
                INNER JOIN lesson l ON l.id_module = m.id_module
                INNER JOIN assignment a ON a.id_lesson = l.id_lesson
                LEFT JOIN assignment_result ar
                    ON ar.id_assignment = a.id_assignment AND ar.id_student = s.id_student
                WHERE cg2.id_group_name = cg.id_group_name
            ) progress_data
        ) progress
        WHERE cg.id_group_name = %s AND cg.id_service_number = %s
        ORDER BY s.last_name, s.first_name
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [group_name, teacher_id])
        return _dictfetchall(cursor)


def teacher_has_student(teacher_id: int, student_id: int):
    sql = """
        SELECT 1
        FROM enrollment e
        INNER JOIN class_group cg ON e.id_group_name = cg.id_group_name
        WHERE e.id_student = %s AND cg.id_service_number = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [student_id, teacher_id])
        return _dictfetchone(cursor) is not None


def get_student_detail_for_teacher(teacher_id: int, student_id: int):
    sql = """
        SELECT
            s.id_student,
            s.username,
            s.first_name,
            s.last_name,
            s.middle_name,
            s.birth_date,
            s.admission_date,
            s.phone
        FROM student s
        WHERE s.id_student = %s
          AND EXISTS (
              SELECT 1
              FROM enrollment e
              INNER JOIN class_group cg ON e.id_group_name = cg.id_group_name
              WHERE e.id_student = s.id_student AND cg.id_service_number = %s
          )
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [student_id, teacher_id])
        return _dictfetchone(cursor)


def get_student_groups_for_teacher(teacher_id: int, student_id: int):
    sql = """
        SELECT
            cg.id_group_name,
            c.id_course,
            c.title AS course_title,
            cg.week_day,
            cg.class_time,
            e.enrollment_date
        FROM enrollment e
        INNER JOIN class_group cg ON e.id_group_name = cg.id_group_name
        INNER JOIN course c ON cg.id_course = c.id_course
        WHERE e.id_student = %s AND cg.id_service_number = %s
        ORDER BY c.title
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [student_id, teacher_id])
        return _dictfetchall(cursor)


def get_student_attendance_for_teacher(teacher_id: int, student_id: int):
    sql = """
        SELECT TOP 20
            cl.class_date,
            cl.class_time,
            c.title AS course_title,
            l.title AS lesson_title,
            ats.status_name AS attendance_status
        FROM attendance a
        INNER JOIN class cl ON a.id_class = cl.id_class
        INNER JOIN class_group cg ON cl.id_group_name = cg.id_group_name
        INNER JOIN course c ON cg.id_course = c.id_course
        INNER JOIN lesson l ON cl.id_lesson = l.id_lesson
        INNER JOIN attendance_status ats ON a.id_attendance_status = ats.id_attendance_status
        WHERE a.id_student = %s AND cg.id_service_number = %s
        ORDER BY cl.class_date DESC, cl.class_time DESC
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [student_id, teacher_id])
        return _dictfetchall(cursor)


def get_student_assignments_for_teacher(teacher_id: int, student_id: int):
    # Важно: на БД без миграций эти колонки могут отсутствовать → строим SQL динамически.
    try:
        ensure_assignment_message_columns()
    except Exception:
        pass

    with connection.cursor() as cursor:
        has_saved = _col_exists(cursor, "dbo.assignment_result_student", "saved_at")
        has_viewed_t = _col_exists(cursor, "dbo.assignment_result_student", "viewed_by_teacher_at")
        has_updated = _col_exists(cursor, "dbo.assignment_result", "comment_updated_at")
        has_viewed_s = _col_exists(cursor, "dbo.assignment_result", "comment_viewed_by_student_at")

        select_cols = [
            "a.id_assignment",
            "a.title AS assignment_title",
            "a.description",
            "l.title AS lesson_title",
            "c.title AS course_title",
            "ar.id_assignment_result",
            "ars.id_assignment_result_status",
            "ars.status_name",
            "ar.comment",
            "sub.[text] AS submission_text",
            "sub.files AS submission_files",
        ]
        if has_saved:
            select_cols.append("sub.saved_at AS submission_saved_at")
        if has_viewed_t:
            select_cols.append("sub.viewed_by_teacher_at AS submission_viewed_by_teacher_at")
        if has_updated:
            select_cols.append("ar.comment_updated_at")
        if has_viewed_s:
            select_cols.append("ar.comment_viewed_by_student_at")

        sql = f"""
            SELECT
                {', '.join(select_cols)}
            FROM assignment a
            INNER JOIN lesson l ON a.id_lesson = l.id_lesson
            INNER JOIN module m ON l.id_module = m.id_module
            INNER JOIN course c ON m.id_course = c.id_course
            LEFT JOIN assignment_result ar
                ON ar.id_assignment = a.id_assignment
               AND ar.id_student = %s
            LEFT JOIN assignment_result_status ars
                ON ar.id_assignment_result_status = ars.id_assignment_result_status
            LEFT JOIN assignment_result_student sub
                ON sub.id_assignment = a.id_assignment
               AND sub.id_student = %s
            WHERE EXISTS (
                  SELECT 1
                  FROM enrollment e
                  INNER JOIN class_group cg ON e.id_group_name = cg.id_group_name
                  WHERE e.id_student = %s
                    AND cg.id_course = c.id_course
                    AND cg.id_service_number = %s
              )
            ORDER BY c.title, l.id_lesson, a.id_assignment
        """
        cursor.execute(sql, [student_id, student_id, student_id, teacher_id])
        return _dictfetchall(cursor)


def get_assignment_result_statuses():
    sql = """
        SELECT id_assignment_result_status, status_name
        FROM assignment_result_status
        ORDER BY id_assignment_result_status
    """
    with connection.cursor() as cursor:
        cursor.execute(sql)
        return _dictfetchall(cursor)


def teacher_can_access_assignment(teacher_id: int, student_id: int, assignment_id: int):
    sql = """
        SELECT 1
        FROM assignment a
        INNER JOIN lesson l ON a.id_lesson = l.id_lesson
        INNER JOIN module m ON l.id_module = m.id_module
        INNER JOIN class_group cg ON cg.id_course = m.id_course
        INNER JOIN enrollment e ON e.id_group_name = cg.id_group_name
        WHERE a.id_assignment = %s
          AND e.id_student = %s
          AND cg.id_service_number = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [assignment_id, student_id, teacher_id])
        return _dictfetchone(cursor) is not None


def teacher_can_edit_lesson(teacher_id: int, lesson_id: int):
    sql = """
        SELECT 1
        FROM lesson l
        INNER JOIN module m ON l.id_module = m.id_module
        INNER JOIN class_group cg ON cg.id_course = m.id_course
        WHERE l.id_lesson = %s AND cg.id_service_number = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [lesson_id, teacher_id])
        return _dictfetchone(cursor) is not None


def get_lesson_by_id(lesson_id: int):
    sql = """
        SELECT id_lesson, id_module, title, files
        FROM lesson
        WHERE id_lesson = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [lesson_id])
        return _dictfetchone(cursor)


def update_lesson_files(lesson_id: int, files_path: str):
    sql = """
        UPDATE lesson
        SET files = %s
        WHERE id_lesson = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [files_path, lesson_id])


def get_assignment_result(student_id: int, assignment_id: int):
    sql = """
        SELECT
            ar.id_assignment_result,
            ar.comment,
            ar.id_assignment_result_status,
            ars.status_name
        FROM assignment_result ar
        LEFT JOIN assignment_result_status ars
            ON ar.id_assignment_result_status = ars.id_assignment_result_status
        WHERE ar.id_student = %s AND ar.id_assignment = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [student_id, assignment_id])
        return _dictfetchone(cursor)


def upsert_assignment_result(
    student_id: int,
    assignment_id: int,
    status_id: int,
    comment=None,
    *,
    preserve_comment: bool = False,
):
    try:
        ensure_assignment_message_columns()
    except Exception:
        pass

    existing_sql = """
        SELECT id_assignment_result, comment
        FROM assignment_result
        WHERE id_student = %s AND id_assignment = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(existing_sql, [student_id, assignment_id])
        row = _dictfetchone(cursor)
        stored_comment = row["comment"] if row and preserve_comment else comment
        comment_is_changing = (stored_comment != row["comment"]) if row else (comment is not None)
        if row:
            has_updated = _col_exists(cursor, "dbo.assignment_result", "comment_updated_at")
            has_viewed = _col_exists(cursor, "dbo.assignment_result", "comment_viewed_by_student_at")
            if has_updated and has_viewed:
                update_sql = """
                    UPDATE assignment_result
                    SET id_assignment_result_status = %s,
                        comment = %s,
                        comment_updated_at = CASE WHEN %s = 1 THEN SYSUTCDATETIME() ELSE comment_updated_at END,
                        comment_viewed_by_student_at = CASE WHEN %s = 1 THEN NULL ELSE comment_viewed_by_student_at END
                    WHERE id_assignment_result = %s
                """
                cursor.execute(
                    update_sql,
                    [
                        status_id,
                        stored_comment,
                        1 if comment_is_changing else 0,
                        1 if comment_is_changing else 0,
                        row["id_assignment_result"],
                    ],
                )
            else:
                update_sql = """
                    UPDATE assignment_result
                    SET id_assignment_result_status = %s,
                        comment = %s
                    WHERE id_assignment_result = %s
                """
                cursor.execute(update_sql, [status_id, stored_comment, row["id_assignment_result"]])
        else:
            has_updated = _col_exists(cursor, "dbo.assignment_result", "comment_updated_at")
            has_viewed = _col_exists(cursor, "dbo.assignment_result", "comment_viewed_by_student_at")
            if has_updated and has_viewed:
                insert_sql = """
                    INSERT INTO assignment_result
                        (id_student, id_assignment, id_assignment_result_status, comment, comment_updated_at, comment_viewed_by_student_at)
                    VALUES (%s, %s, %s, %s, CASE WHEN %s IS NULL OR LTRIM(RTRIM(%s)) = '' THEN NULL ELSE SYSUTCDATETIME() END, NULL)
                """
                cursor.execute(insert_sql, [student_id, assignment_id, status_id, comment, comment, comment])
            else:
                insert_sql = """
                    INSERT INTO assignment_result
                        (id_student, id_assignment, id_assignment_result_status, comment)
                    VALUES (%s, %s, %s, %s)
                """
                cursor.execute(insert_sql, [student_id, assignment_id, status_id, comment])


def update_assignment_comment(student_id: int, assignment_id: int, comment: str | None):
    with connection.cursor() as cursor:
        has_updated = _col_exists(cursor, "dbo.assignment_result", "comment_updated_at")
        has_viewed = _col_exists(cursor, "dbo.assignment_result", "comment_viewed_by_student_at")
        if has_updated and has_viewed:
            sql = """
                UPDATE assignment_result
                SET comment = %s,
                    comment_updated_at = CASE WHEN %s IS NULL OR LTRIM(RTRIM(%s)) = '' THEN NULL ELSE SYSUTCDATETIME() END,
                    comment_viewed_by_student_at = NULL
                WHERE id_student = %s AND id_assignment = %s
            """
            cursor.execute(sql, [comment, comment, comment, student_id, assignment_id])
        else:
            sql = """
                UPDATE assignment_result
                SET comment = %s
                WHERE id_student = %s AND id_assignment = %s
            """
            cursor.execute(sql, [comment, student_id, assignment_id])
        if cursor.rowcount == 0:
            statuses = get_assignment_result_statuses()
            if not statuses:
                raise ValueError("Нет доступных статусов для сохранения комментария")
            upsert_assignment_result(
                student_id,
                assignment_id,
                statuses[0]["id_assignment_result_status"],
                comment,
            )


def delete_assignment_result(student_id: int, assignment_id: int):
    sql = """
        DELETE FROM assignment_result
        WHERE id_student = %s AND id_assignment = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [student_id, assignment_id])


def get_course_assignments_for_teacher(teacher_id: int, course_id: int):
    sql = """
        SELECT
            a.id_assignment,
            a.id_lesson,
            a.title,
            a.description
        FROM assignment a
        INNER JOIN lesson l ON a.id_lesson = l.id_lesson
        INNER JOIN module m ON l.id_module = m.id_module
        WHERE m.id_course = %s
          AND EXISTS (
              SELECT 1
              FROM class_group cg
              WHERE cg.id_course = %s AND cg.id_service_number = %s
          )
        ORDER BY l.id_lesson, a.id_assignment
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [course_id, course_id, teacher_id])
        return _dictfetchall(cursor)


def student_can_access_assignment(student_id: int, assignment_id: int):
    sql = """
        SELECT 1
        FROM assignment a
        INNER JOIN lesson l ON a.id_lesson = l.id_lesson
        INNER JOIN module m ON l.id_module = m.id_module
        INNER JOIN class_group cg ON cg.id_course = m.id_course
        INNER JOIN enrollment e ON e.id_group_name = cg.id_group_name
        WHERE a.id_assignment = %s AND e.id_student = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [assignment_id, student_id])
        return _dictfetchone(cursor) is not None


def _next_assignment_result_student_id(cursor):
    cursor.execute(
        """
        SELECT ISNULL(MAX(id_assignment_result_student), 0) + 1
        FROM assignment_result_student WITH (UPDLOCK, HOLDLOCK)
        """
    )
    row = cursor.fetchone()
    return row[0] if row else 1


def _assignment_result_student_has_identity(cursor):
    cursor.execute(
        """
        SELECT CAST(c.is_identity AS INT)
        FROM sys.columns c
        WHERE c.object_id = OBJECT_ID(N'assignment_result_student')
          AND c.name = N'id_assignment_result_student'
        """
    )
    row = cursor.fetchone()
    return bool(row and row[0])


def get_assignment_submission(student_id: int, assignment_id: int):
    with connection.cursor() as cursor:
        has_saved = _col_exists(cursor, "dbo.assignment_result_student", "saved_at")
        has_viewed = _col_exists(cursor, "dbo.assignment_result_student", "viewed_by_teacher_at")
        cols = ["id_assignment_result_student", "[text]", "files"]
        if has_saved:
            cols.append("saved_at")
        if has_viewed:
            cols.append("viewed_by_teacher_at")
        sql = f"""
            SELECT {', '.join(cols)}
            FROM assignment_result_student
            WHERE id_student = %s AND id_assignment = %s
        """
        cursor.execute(sql, [student_id, assignment_id])
        return _dictfetchone(cursor)


def upsert_assignment_submission(
    student_id: int,
    assignment_id: int,
    text=None,
    files=None,
    *,
    preserve_files: bool = False,
):
    # Чтобы не ловить 500 на голой БД без миграций
    try:
        ensure_assignment_message_columns()
    except Exception:
        # Если нет прав на ALTER TABLE, просто продолжим с legacy SQL ниже
        pass

    existing_sql = """
        SELECT id_assignment_result_student, files
        FROM assignment_result_student
        WHERE id_student = %s AND id_assignment = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(existing_sql, [student_id, assignment_id])
        row = _dictfetchone(cursor)
        stored_files = row["files"] if row and preserve_files else files
        if row:
            has_saved = _col_exists(cursor, "dbo.assignment_result_student", "saved_at")
            has_viewed = _col_exists(cursor, "dbo.assignment_result_student", "viewed_by_teacher_at")
            if has_saved and has_viewed:
                update_sql = """
                    UPDATE assignment_result_student
                    SET [text] = %s,
                        files = %s,
                        saved_at = SYSUTCDATETIME(),
                        viewed_by_teacher_at = NULL
                    WHERE id_assignment_result_student = %s
                """
                cursor.execute(
                    update_sql,
                    [text, stored_files, row["id_assignment_result_student"]],
                )
            else:
                update_sql = """
                    UPDATE assignment_result_student
                    SET [text] = %s,
                        files = %s
                    WHERE id_assignment_result_student = %s
                """
                cursor.execute(
                    update_sql,
                    [text, stored_files, row["id_assignment_result_student"]],
                )
        else:
            has_identity = _assignment_result_student_has_identity(cursor)
            if has_identity:
                has_saved = _col_exists(cursor, "dbo.assignment_result_student", "saved_at")
                has_viewed = _col_exists(cursor, "dbo.assignment_result_student", "viewed_by_teacher_at")
                if has_saved and has_viewed:
                    insert_sql = """
                        INSERT INTO assignment_result_student
                            (id_student, id_assignment, [text], files, saved_at, viewed_by_teacher_at)
                        VALUES (%s, %s, %s, %s, SYSUTCDATETIME(), NULL)
                    """
                    cursor.execute(insert_sql, [student_id, assignment_id, text, files])
                else:
                    insert_sql = """
                        INSERT INTO assignment_result_student
                            (id_student, id_assignment, [text], files)
                        VALUES (%s, %s, %s, %s)
                    """
                    cursor.execute(insert_sql, [student_id, assignment_id, text, files])
            else:
                next_id = _next_assignment_result_student_id(cursor)
                has_saved = _col_exists(cursor, "dbo.assignment_result_student", "saved_at")
                has_viewed = _col_exists(cursor, "dbo.assignment_result_student", "viewed_by_teacher_at")
                if has_saved and has_viewed:
                    insert_sql = """
                        INSERT INTO assignment_result_student
                            (id_assignment_result_student, id_student, id_assignment, [text], files, saved_at, viewed_by_teacher_at)
                        VALUES (%s, %s, %s, %s, %s, SYSUTCDATETIME(), NULL)
                    """
                    cursor.execute(
                        insert_sql,
                        [next_id, student_id, assignment_id, text, files],
                    )
                else:
                    insert_sql = """
                        INSERT INTO assignment_result_student
                            (id_assignment_result_student, id_student, id_assignment, [text], files)
                        VALUES (%s, %s, %s, %s, %s)
                    """
                    cursor.execute(
                        insert_sql,
                        [next_id, student_id, assignment_id, text, files],
                    )


def mark_student_submissions_viewed_by_teacher(teacher_id: int, student_id: int) -> int:
    """
    Помечает решения ученика как просмотренные преподавателем (когда преподаватель открыл карточку ученика).
    """
    with connection.cursor() as cursor:
        if not _col_exists(cursor, "dbo.assignment_result_student", "viewed_by_teacher_at"):
            return 0

    sql = """
        UPDATE sub
        SET viewed_by_teacher_at = SYSUTCDATETIME()
        FROM assignment_result_student sub
        WHERE sub.id_student = %s
          AND sub.viewed_by_teacher_at IS NULL
          AND (ISNULL(LTRIM(RTRIM(sub.[text])), '') <> '' OR sub.files IS NOT NULL)
          AND EXISTS (
              SELECT 1
              FROM assignment a
              INNER JOIN lesson l ON a.id_lesson = l.id_lesson
              INNER JOIN module m ON l.id_module = m.id_module
              INNER JOIN class_group cg ON cg.id_course = m.id_course
              INNER JOIN enrollment e ON e.id_group_name = cg.id_group_name
              WHERE a.id_assignment = sub.id_assignment
                AND e.id_student = sub.id_student
                AND cg.id_service_number = %s
          )
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [student_id, teacher_id])
        return cursor.rowcount


def mark_student_comments_viewed(student_id: int, course_id: int) -> int:
    """
    Помечает комментарии преподавателя как просмотренные учеником при открытии курса.
    """
    with connection.cursor() as cursor:
        has_updated = _col_exists(cursor, "dbo.assignment_result", "comment_updated_at")
        has_viewed = _col_exists(cursor, "dbo.assignment_result", "comment_viewed_by_student_at")
        if not (has_updated and has_viewed):
            return 0

    sql = """
        UPDATE ar
        SET comment_viewed_by_student_at = SYSUTCDATETIME()
        FROM assignment_result ar
        INNER JOIN assignment a ON ar.id_assignment = a.id_assignment
        INNER JOIN lesson l ON a.id_lesson = l.id_lesson
        INNER JOIN module m ON l.id_module = m.id_module
        WHERE ar.id_student = %s
          AND m.id_course = %s
          AND ar.comment IS NOT NULL
          AND LTRIM(RTRIM(ar.comment)) <> ''
          AND (
              ar.comment_viewed_by_student_at IS NULL
              OR (ar.comment_updated_at IS NOT NULL AND ar.comment_viewed_by_student_at < ar.comment_updated_at)
          )
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [student_id, course_id])
        return cursor.rowcount


def get_course_assignments(student_id: int, course_id: int):
    try:
        ensure_assignment_message_columns()
    except Exception:
        pass

    with connection.cursor() as cursor:
        has_saved = _col_exists(cursor, "dbo.assignment_result_student", "saved_at")
        has_viewed_t = _col_exists(cursor, "dbo.assignment_result_student", "viewed_by_teacher_at")
        has_updated = _col_exists(cursor, "dbo.assignment_result", "comment_updated_at")
        has_viewed_s = _col_exists(cursor, "dbo.assignment_result", "comment_viewed_by_student_at")

        select_cols = [
            "a.id_assignment",
            "a.id_lesson",
            "a.title",
            "a.description",
            "l.title AS lesson_title",
            "ar.id_assignment_result_status",
            "ars.status_name",
            "ar.comment",
            "sub.[text] AS submission_text",
            "sub.files AS submission_files",
        ]
        if has_updated:
            select_cols.append("ar.comment_updated_at")
        if has_viewed_s:
            select_cols.append("ar.comment_viewed_by_student_at")
        if has_saved:
            select_cols.append("sub.saved_at AS submission_saved_at")
        if has_viewed_t:
            select_cols.append("sub.viewed_by_teacher_at AS submission_viewed_by_teacher_at")

        sql = f"""
            SELECT
                {', '.join(select_cols)}
            FROM assignment a
            INNER JOIN lesson l ON a.id_lesson = l.id_lesson
            INNER JOIN module m ON l.id_module = m.id_module
            LEFT JOIN assignment_result ar
                ON ar.id_assignment = a.id_assignment
               AND ar.id_student = %s
            LEFT JOIN assignment_result_status ars
                ON ar.id_assignment_result_status = ars.id_assignment_result_status
            LEFT JOIN assignment_result_student sub
                ON sub.id_assignment = a.id_assignment
               AND sub.id_student = %s
            WHERE m.id_course = %s
              AND EXISTS (
                  SELECT 1
                  FROM enrollment e
                  INNER JOIN class_group cg ON e.id_group_name = cg.id_group_name
                  WHERE e.id_student = %s AND cg.id_course = %s
              )
            ORDER BY l.id_lesson, a.id_assignment
        """
        cursor.execute(sql, [student_id, student_id, course_id, student_id, course_id])
        return _dictfetchall(cursor)


def get_group_classes(teacher_id: int, group_name: str):
    sql = """
        SELECT TOP 30
            cl.id_class,
            cl.class_date,
            cl.class_time,
            l.title AS lesson_title,
            cs.status_name AS class_status
        FROM class cl
        INNER JOIN lesson l ON cl.id_lesson = l.id_lesson
        INNER JOIN class_status cs ON cl.id_class_status = cs.id_class_status
        INNER JOIN class_group cg ON cl.id_group_name = cg.id_group_name
        WHERE cl.id_group_name = %s AND cg.id_service_number = %s
        ORDER BY cl.class_date DESC, cl.class_time DESC
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [group_name, teacher_id])
        return _dictfetchall(cursor)


def teacher_owns_class(teacher_id: int, group_name: str, class_id: int):
    sql = """
        SELECT 1
        FROM class cl
        INNER JOIN class_group cg ON cl.id_group_name = cg.id_group_name
        WHERE cl.id_class = %s
          AND cl.id_group_name = %s
          AND cg.id_service_number = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [class_id, group_name, teacher_id])
        return _dictfetchone(cursor) is not None


def get_attendance_statuses():
    sql = """
        SELECT id_attendance_status, status_name
        FROM attendance_status
        ORDER BY id_attendance_status
    """
    with connection.cursor() as cursor:
        cursor.execute(sql)
        return _dictfetchall(cursor)


def get_class_attendance(teacher_id: int, group_name: str, class_id: int):
    sql = """
        SELECT
            s.id_student,
            s.first_name,
            s.last_name,
            s.middle_name,
            a.id_attendance,
            a.id_attendance_status,
            ats.status_name
        FROM enrollment e
        INNER JOIN student s ON e.id_student = s.id_student
        INNER JOIN class_group cg ON e.id_group_name = cg.id_group_name
        LEFT JOIN attendance a
            ON a.id_student = s.id_student AND a.id_class = %s
        LEFT JOIN attendance_status ats
            ON a.id_attendance_status = ats.id_attendance_status
        WHERE e.id_group_name = %s AND cg.id_service_number = %s
        ORDER BY s.last_name, s.first_name
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [class_id, group_name, teacher_id])
        return _dictfetchall(cursor)


def upsert_attendance(student_id: int, class_id: int, status_id: int):
    existing_sql = """
        SELECT id_attendance
        FROM attendance
        WHERE id_student = %s AND id_class = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(existing_sql, [student_id, class_id])
        row = _dictfetchone(cursor)
        if row:
            update_sql = """
                UPDATE attendance
                SET id_attendance_status = %s
                WHERE id_attendance = %s
            """
            cursor.execute(update_sql, [status_id, row["id_attendance"]])
        else:
            insert_sql = """
                INSERT INTO attendance (id_student, id_class, id_attendance_status)
                VALUES (%s, %s, %s)
            """
            cursor.execute(insert_sql, [student_id, class_id, status_id])
