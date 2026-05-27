from rest_framework import authentication, exceptions

from api import queries


class StudentUser:
    role = "student"
    is_authenticated = True

    def __init__(self, student_id: int, username: str, full_name: str):
        self.id = student_id
        self.student_id = student_id
        self.username = username
        self.full_name = full_name


class TeacherUser:
    role = "teacher"
    is_authenticated = True

    def __init__(self, teacher_id: int, username: str, full_name: str):
        self.id = teacher_id
        self.teacher_id = teacher_id
        self.username = username
        self.full_name = full_name


class AdminUser:
    role = "admin"
    is_authenticated = True

    def __init__(self, admin_id: int, username: str, full_name: str, position_title: str):
        self.id = admin_id
        self.admin_id = admin_id
        self.username = username
        self.full_name = full_name
        self.position_title = position_title


def _build_full_name(profile):
    name_parts = [profile["last_name"], profile["first_name"]]
    if profile.get("middle_name"):
        name_parts.append(profile["middle_name"])
    return " ".join(name_parts)


def parse_token(token: str):
    # legacy tokens role:id (backward compatible)
    if ":" in token:
        role, id_part = token.split(":", 1)
        if role not in ("student", "teacher", "admin"):
            raise ValueError("Неверный токен")
        return role, int(id_part)
    return None, None


class AlgoritmikaTokenAuthentication(authentication.BaseAuthentication):
    keyword = "Token"

    def authenticate(self, request):
        header = authentication.get_authorization_header(request).decode("utf-8")
        if not header:
            return None

        parts = header.split()
        if len(parts) != 2 or parts[0] != self.keyword:
            return None

        raw_token = parts[1]

        # New sessions (preferred)
        session = None
        try:
            session = queries.get_active_user_session(raw_token)
        except Exception:
            session = None

        if session:
            role = session["role"]
            user_id = session["user_id"]
            queries.touch_user_session(raw_token)
        else:
            # Legacy fallback
            try:
                role, user_id = parse_token(raw_token)
            except ValueError as exc:
                raise exceptions.AuthenticationFailed("Неверный токен") from exc
            if not role:
                raise exceptions.AuthenticationFailed("Сессия истекла. Войдите снова.")

        if role == "student":
            profile = queries.get_student_profile(user_id)
            if not profile:
                raise exceptions.AuthenticationFailed("Ученик не найден")
            user = StudentUser(
                student_id=profile["id_student"],
                username=profile["username"].strip(),
                full_name=_build_full_name(profile),
            )
            return (user, None)

        if role == "teacher":
            profile = queries.get_teacher_profile(user_id)
            if not profile:
                raise exceptions.AuthenticationFailed("Преподаватель не найден")
            user = TeacherUser(
                teacher_id=profile["id_service_number"],
                username=profile["username"].strip(),
                full_name=_build_full_name(profile),
            )
            return (user, None)

        if role == "admin":
            profile = queries.get_admin_profile(user_id)
            if not profile:
                raise exceptions.AuthenticationFailed("Администратор не найден")
            user = AdminUser(
                admin_id=profile["id_service_number"],
                username=profile["username"].strip(),
                full_name=_build_full_name(profile),
                position_title=profile["position_title"],
            )
            return (user, None)

        raise exceptions.AuthenticationFailed("Неверный токен")


# Backward-compatible alias
StudentTokenAuthentication = AlgoritmikaTokenAuthentication
