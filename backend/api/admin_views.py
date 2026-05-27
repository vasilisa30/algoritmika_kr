import logging
from urllib.parse import unquote

from django.db import DatabaseError, IntegrityError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from api import admin_queries
from api.password_utils import validate_password, validate_username
from api.admin_serializers import (
    serialize_course_row,
    serialize_enrollment_row,
    serialize_group_row,
    serialize_student_row,
    serialize_teacher_row,
)
from api.admin_utils import paginated_response, parse_pagination
from api.permissions import IsAdmin

logger = logging.getLogger(__name__)


def _api_error(exc, message="Ошибка сервера"):
    logger.exception(message)
    detail = str(exc) if str(exc) else message
    if isinstance(exc, DatabaseError):
        detail = "Ошибка базы данных. Проверьте подключение к SQL Server."
    if isinstance(exc, IntegrityError):
        detail = "Нарушение ограничений базы данных. Проверьте связанные записи."
    return Response({"detail": detail}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AdminLookupsView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        try:
            return Response(
                {
                    "positions": admin_queries.list_positions(),
                    "branches": [
                        {"name": b["id_branch_name"], "address": b.get("address")}
                        for b in admin_queries.list_branches()
                    ],
                    "course_statuses": admin_queries.list_course_statuses(),
                    "group_statuses": admin_queries.list_group_statuses(),
                    "teachers": [
                        {
                            "id": t["id_service_number"],
                            "full_name": " ".join(
                                filter(
                                    None,
                                    [t["last_name"], t["first_name"], t.get("middle_name")],
                                )
                            ),
                        }
                        for t in admin_queries.list_teachers_dropdown()
                    ],
                    "courses": admin_queries.list_courses_dropdown(),
                }
            )
        except Exception as exc:
            return _api_error(exc, "lookups")


class AdminStudentListCreateView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        page, page_size, offset, search = parse_pagination(request)
        try:
            rows, count = admin_queries.list_students(search, offset, page_size)
            results = [serialize_student_row(r) for r in rows]
            return Response(paginated_response(results, count, page, page_size))
        except Exception as exc:
            return _api_error(exc, "admin-students-list")

    def post(self, request):
        data = request.data
        required = ["username", "password", "first_name", "last_name", "birth_date", "admission_date"]
        missing = [f for f in required if not data.get(f)]
        if missing:
            return Response(
                {"detail": f"Обязательные поля: {', '.join(missing)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        username_error = validate_username(data.get("username"))
        if username_error:
            return Response({"detail": username_error}, status=status.HTTP_400_BAD_REQUEST)
        password_error = validate_password(data.get("password"))
        if password_error:
            return Response({"detail": password_error}, status=status.HTTP_400_BAD_REQUEST)
        if admin_queries.student_username_exists(data["username"]):
            return Response(
                {"detail": "Ученик с таким логином уже существует."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            student_id = admin_queries.create_student(data)
            row = admin_queries.get_student(student_id)
            return Response(serialize_student_row(row), status=status.HTTP_201_CREATED)
        except Exception as exc:
            return _api_error(exc, "admin-students-create")


class AdminStudentDetailView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request, student_id):
        row = admin_queries.get_student(student_id)
        if not row:
            return Response({"detail": "Не найден"}, status=status.HTTP_404_NOT_FOUND)
        return Response(serialize_student_row(row))

    def patch(self, request, student_id):
        row = admin_queries.get_student(student_id)
        if not row:
            return Response({"detail": "Не найден"}, status=status.HTTP_404_NOT_FOUND)
        data = request.data
        if "username" in data:
            username_error = validate_username(data.get("username"))
            if username_error:
                return Response({"detail": username_error}, status=status.HTTP_400_BAD_REQUEST)
        if "password" in data:
            password_error = validate_password(data.get("password"))
            if password_error:
                return Response({"detail": password_error}, status=status.HTTP_400_BAD_REQUEST)
        if "username" in data and data["username"].strip() != (row["username"] or "").strip():
            if admin_queries.student_username_exists(data["username"], exclude_id=student_id):
                return Response(
                    {"detail": "Ученик с таким логином уже существует."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        try:
            admin_queries.update_student(student_id, data)
            row = admin_queries.get_student(student_id)
            return Response(serialize_student_row(row))
        except Exception as exc:
            return _api_error(exc, "admin-students-update")

    def delete(self, request, student_id):
        try:
            if not admin_queries.delete_student(student_id):
                return Response({"detail": "Не найден"}, status=status.HTTP_404_NOT_FOUND)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Exception as exc:
            return _api_error(exc, "admin-students-delete")


class AdminTeacherListCreateView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        page, page_size, offset, search = parse_pagination(request)
        try:
            rows, count = admin_queries.list_teachers(search, offset, page_size)
            results = [serialize_teacher_row(r) for r in rows]
            return Response(paginated_response(results, count, page, page_size))
        except Exception as exc:
            return _api_error(exc, "admin-teachers-list")

    def post(self, request):
        data = request.data
        required = [
            "username",
            "password",
            "first_name",
            "last_name",
            "inn",
            "phone",
            "email",
            "birth_date",
            "hire_date",
        ]
        missing = [f for f in required if not data.get(f)]
        if missing:
            return Response(
                {"detail": f"Обязательные поля: {', '.join(missing)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            teacher_id = admin_queries.create_teacher(data)
            row = admin_queries.get_teacher(teacher_id)
            return Response(serialize_teacher_row(row), status=status.HTTP_201_CREATED)
        except Exception as exc:
            return _api_error(exc, "admin-teachers-create")


class AdminTeacherDetailView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request, teacher_id):
        row = admin_queries.get_teacher(teacher_id)
        if not row:
            return Response({"detail": "Не найден"}, status=status.HTTP_404_NOT_FOUND)
        return Response(serialize_teacher_row(row))

    def patch(self, request, teacher_id):
        row = admin_queries.get_teacher(teacher_id)
        if not row:
            return Response({"detail": "Не найден"}, status=status.HTTP_404_NOT_FOUND)
        data = request.data
        if "password" in data:
            password_error = validate_password(data.get("password"))
            if password_error:
                return Response({"detail": password_error}, status=status.HTTP_400_BAD_REQUEST)
        if "username" in data and data["username"].strip() != (row["username"] or "").strip():
            if admin_queries.teacher_username_exists(data["username"], exclude_id=teacher_id):
                return Response(
                    {"detail": "Преподаватель с таким логином уже существует."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        try:
            admin_queries.update_teacher(teacher_id, data)
            row = admin_queries.get_teacher(teacher_id)
            return Response(serialize_teacher_row(row))
        except Exception as exc:
            return _api_error(exc, "admin-teachers-update")

    def delete(self, request, teacher_id):
        try:
            if not admin_queries.delete_teacher(teacher_id):
                return Response({"detail": "Не найден"}, status=status.HTTP_404_NOT_FOUND)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Exception as exc:
            return _api_error(exc, "admin-teachers-delete")


class AdminCourseListCreateView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        page, page_size, offset, search = parse_pagination(request)
        try:
            rows, count = admin_queries.list_courses(search, offset, page_size)
            results = [serialize_course_row(r) for r in rows]
            return Response(paginated_response(results, count, page, page_size))
        except Exception as exc:
            return _api_error(exc, "admin-courses-list")

    def post(self, request):
        data = request.data
        if not data.get("title") or data.get("id_course_status") is None:
            return Response(
                {"detail": "Обязательны title и id_course_status"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            course_id = admin_queries.create_course(data)
            row = admin_queries.get_course(course_id)
            return Response(serialize_course_row(row), status=status.HTTP_201_CREATED)
        except Exception as exc:
            return _api_error(exc, "admin-courses-create")


class AdminCourseDetailView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request, course_id):
        row = admin_queries.get_course(course_id)
        if not row:
            return Response({"detail": "Не найден"}, status=status.HTTP_404_NOT_FOUND)
        return Response(serialize_course_row(row))

    def patch(self, request, course_id):
        if not admin_queries.get_course(course_id):
            return Response({"detail": "Не найден"}, status=status.HTTP_404_NOT_FOUND)
        try:
            admin_queries.update_course(course_id, request.data)
            row = admin_queries.get_course(course_id)
            return Response(serialize_course_row(row))
        except Exception as exc:
            return _api_error(exc, "admin-courses-update")

    def delete(self, request, course_id):
        try:
            if not admin_queries.delete_course(course_id):
                return Response({"detail": "Не найден"}, status=status.HTTP_404_NOT_FOUND)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Exception as exc:
            return _api_error(exc, "admin-courses-delete")


class AdminGroupListCreateView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        page, page_size, offset, search = parse_pagination(request)
        try:
            rows, count = admin_queries.list_groups(search, offset, page_size)
            results = [serialize_group_row(r) for r in rows]
            return Response(paginated_response(results, count, page, page_size))
        except Exception as exc:
            return _api_error(exc, "admin-groups-list")

    def post(self, request):
        data = request.data
        if not data.get("id_group_name") or data.get("id_course") is None:
            return Response(
                {"detail": "Обязательны id_group_name и id_course"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if data.get("id_group_status") is None:
            data["id_group_status"] = 1
        try:
            name = admin_queries.create_group(data)
            row = admin_queries.get_group(name)
            return Response(serialize_group_row(row), status=status.HTTP_201_CREATED)
        except Exception as exc:
            return _api_error(exc, "admin-groups-create")


class AdminGroupDetailView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request, group_name):
        group_name = unquote(group_name)
        row = admin_queries.get_group(group_name)
        if not row:
            return Response({"detail": "Не найдена"}, status=status.HTTP_404_NOT_FOUND)
        return Response(serialize_group_row(row))

    def patch(self, request, group_name):
        group_name = unquote(group_name)
        if not admin_queries.get_group(group_name):
            return Response({"detail": "Не найдена"}, status=status.HTTP_404_NOT_FOUND)
        try:
            admin_queries.update_group(group_name, request.data)
            row = admin_queries.get_group(group_name)
            return Response(serialize_group_row(row))
        except Exception as exc:
            return _api_error(exc, "admin-groups-update")

    def delete(self, request, group_name):
        group_name = unquote(group_name)
        try:
            if not admin_queries.delete_group(group_name):
                return Response({"detail": "Не найдена"}, status=status.HTTP_404_NOT_FOUND)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Exception as exc:
            return _api_error(exc, "admin-groups-delete")


class AdminEnrollmentListCreateView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        page, page_size, offset, search = parse_pagination(request)
        try:
            rows, count = admin_queries.list_enrollments(search, offset, page_size)
            results = [serialize_enrollment_row(r) for r in rows]
            return Response(paginated_response(results, count, page, page_size))
        except Exception as exc:
            return _api_error(exc, "admin-enrollments-list")

    def post(self, request):
        data = request.data
        if not data.get("id_student") or not data.get("id_group_name"):
            return Response(
                {"detail": "Обязательны id_student и id_group_name"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            enrollment_id = admin_queries.create_enrollment(data)
            return Response({"id": enrollment_id}, status=status.HTTP_201_CREATED)
        except Exception as exc:
            return _api_error(exc, "admin-enrollments-create")


class AdminEnrollmentDetailView(APIView):
    permission_classes = [IsAdmin]

    def delete(self, request, enrollment_id):
        try:
            if not admin_queries.delete_enrollment(enrollment_id):
                return Response({"detail": "Не найдено"}, status=status.HTTP_404_NOT_FOUND)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Exception as exc:
            return _api_error(exc, "admin-enrollments-delete")
