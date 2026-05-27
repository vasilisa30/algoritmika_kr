import logging
from pathlib import Path
from urllib.parse import unquote

from django.conf import settings
from django.db import DatabaseError, transaction
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from api import queries
from api.permissions import IsStudent, IsTeacher
from api.serializers import (
    LoginSerializer,
    format_location,
    serialize_course_row,
    serialize_group_student_row,
    serialize_schedule_row,
    serialize_teacher_group_row,
    _full_name_from_row,
)

logger = logging.getLogger(__name__)


def _api_error(exc, message="Ошибка сервера"):
    logger.exception(message)
    queries.create_audit_log("ERROR", "api_error", details={"message": message, "error": str(exc)})
    detail = str(exc) if str(exc) else message
    if isinstance(exc, DatabaseError):
        if settings.DEBUG and detail:
            detail = f"Ошибка базы данных: {detail}"
        else:
            detail = "Ошибка базы данных. Проверьте подключение к SQL Server."
    elif isinstance(exc, ValueError):
        detail = str(exc)
    return Response({"detail": detail}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def _user_payload(user_id, username, full_name):
    return {"id": user_id, "username": username, "full_name": full_name}


def _media_url(files_path):
    if not files_path:
        return None
    normalized = str(files_path).replace("\\", "/").lstrip("/")
    return f"{settings.MEDIA_URL}{normalized}"


def _submission_payload(row):
    if not row:
        return None
    files_path = row.get("submission_files") or row.get("files")
    text = row.get("submission_text")
    if text is None:
        text = row.get("text")
    if text is None and not files_path:
        return None
    if text == "" and not files_path:
        return None
    return {
        "text": text or "",
        "files": files_path,
        "file_url": _media_url(files_path),
        "saved_at": row.get("submission_saved_at").isoformat()
        if row.get("submission_saved_at")
        else (row.get("saved_at").isoformat() if row.get("saved_at") else None),
        "viewed_by_teacher_at": row.get("submission_viewed_by_teacher_at").isoformat()
        if row.get("submission_viewed_by_teacher_at")
        else (row.get("viewed_by_teacher_at").isoformat() if row.get("viewed_by_teacher_at") else None),
    }


def _assignment_payload(assignment):
    return {
        "id": assignment["id_assignment"],
        "title": assignment["title"],
        "description": assignment.get("description"),
        "status": assignment.get("status_name") or "Не сдано",
        "status_id": assignment.get("id_assignment_result_status"),
        "comment": assignment.get("comment"),
        "comment_updated_at": assignment.get("comment_updated_at").isoformat()
        if assignment.get("comment_updated_at")
        else None,
        "comment_viewed_by_student_at": assignment.get("comment_viewed_by_student_at").isoformat()
        if assignment.get("comment_viewed_by_student_at")
        else None,
        "submission": _submission_payload(assignment),
    }


def _lesson_payload(lesson, assignments=None):
    payload = {
        "id": lesson["id_lesson"],
        "title": lesson["title"],
        "description": lesson.get("description"),
        "homework": lesson.get("homework"),
        "files": lesson.get("files"),
        "file_url": _media_url(lesson.get("files")),
    }
    if assignments is not None:
        payload["assignments"] = assignments
    return payload


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data["username"]
        password = serializer.validated_data["password"]
        role = serializer.validated_data["role"]

        if role == "teacher":
            return self._login_teacher(request, username, password)
        if role == "admin":
            return self._login_admin(request, username, password)
        return self._login_student(request, username, password)

    def _login_student(self, request, username, password):
        student = queries.get_student_by_credentials(username, password)
        if not student:
            queries.create_audit_log("WARNING", "login_failed", role="student", details={"username": username})
            return Response(
                {"detail": "Неверный логин или пароль"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        full_name = _full_name_from_row(student)
        user = _user_payload(student["id_student"], student["username"].strip(), full_name)
        token = queries.create_user_session(
            "student",
            student["id_student"],
            request.META.get("REMOTE_ADDR"),
            request.META.get("HTTP_USER_AGENT", ""),
        )
        queries.create_audit_log("INFO", "login_success", role="student", user_id=student["id_student"])
        return Response(
            {
                "token": token,
                "role": "student",
                "user": user,
                "student": user,
            }
        )

    def _login_teacher(self, request, username, password):
        teacher = queries.get_teacher_by_credentials(username, password)
        if not teacher:
            queries.create_audit_log("WARNING", "login_failed", role="teacher", details={"username": username})
            return Response(
                {"detail": "Неверный логин или пароль"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        full_name = _full_name_from_row(teacher)
        user = _user_payload(
            teacher["id_service_number"], teacher["username"].strip(), full_name
        )
        token = queries.create_user_session(
            "teacher",
            teacher["id_service_number"],
            request.META.get("REMOTE_ADDR"),
            request.META.get("HTTP_USER_AGENT", ""),
        )
        queries.create_audit_log("INFO", "login_success", role="teacher", user_id=teacher["id_service_number"])
        return Response(
            {
                "token": token,
                "role": "teacher",
                "user": user,
            }
        )

    def _login_admin(self, request, username, password):
        admin = queries.get_admin_by_credentials(username, password)
        if not admin:
            queries.create_audit_log("WARNING", "login_failed", role="admin", details={"username": username})
            return Response(
                {"detail": "Неверный логин или пароль"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        full_name = _full_name_from_row(admin)
        user = {
            **_user_payload(
                admin["id_service_number"], admin["username"].strip(), full_name
            ),
            "position_title": admin["position_title"],
        }
        token = queries.create_user_session(
            "admin",
            admin["id_service_number"],
            request.META.get("REMOTE_ADDR"),
            request.META.get("HTTP_USER_AGENT", ""),
        )
        queries.create_audit_log("INFO", "login_success", role="admin", user_id=admin["id_service_number"])
        return Response(
            {
                "token": token,
                "role": "admin",
                "user": user,
            }
        )


class LogoutView(APIView):
    def post(self, request):
        header = request.headers.get("Authorization", "")
        token = ""
        if header.startswith("Token "):
            token = header[6:].strip()
        if token:
            queries.invalidate_user_session(token)
        queries.create_audit_log("INFO", "logout", role=getattr(request.user, "role", None))
        return Response({"detail": "OK"})


class StudentProfileView(APIView):
    permission_classes = [IsStudent]

    def get(self, request):
        profile = queries.get_student_profile(request.user.student_id)
        if not profile:
            return Response({"detail": "Не найден"}, status=status.HTTP_404_NOT_FOUND)

        return Response(
            {
                "id": profile["id_student"],
                "username": profile["username"].strip(),
                "full_name": _full_name_from_row(profile),
                "birth_date": profile["birth_date"].isoformat()
                if profile.get("birth_date")
                else None,
                "admission_date": profile["admission_date"].isoformat()
                if profile.get("admission_date")
                else None,
                "phone": profile.get("phone"),
            }
        )


class StudentCoursesView(APIView):
    permission_classes = [IsStudent]

    def get(self, request):
        try:
            rows = queries.get_student_courses(request.user.student_id)
            return Response([serialize_course_row(row) for row in rows])
        except Exception as exc:
            return _api_error(exc, "courses")


class StudentScheduleView(APIView):
    permission_classes = [IsStudent]

    def get(self, request):
        try:
            rows = queries.get_student_schedule(request.user.student_id)
            return Response([serialize_schedule_row(row) for row in rows])
        except Exception as exc:
            return _api_error(exc, "schedule")


class CourseDetailView(APIView):
    permission_classes = [IsStudent]

    def get(self, request, course_id):
        try:
            return self._get_course(request, course_id)
        except Exception as exc:
            return _api_error(exc, "course-detail")

    def _get_course(self, request, course_id):
        student_id = request.user.student_id
        course = queries.get_course_detail(student_id, course_id)
        if not course:
            return Response({"detail": "Курс не найден"}, status=status.HTTP_404_NOT_FOUND)

        # При открытии курса считаем, что ученик увидел комментарии преподавателя
        try:
            queries.mark_student_comments_viewed(student_id, course_id)
        except Exception:
            # Не блокируем выдачу курса из-за меток просмотра
            pass

        modules = queries.get_course_modules(student_id, course_id)
        lessons = queries.get_course_lessons(student_id, course_id)
        assignments = queries.get_course_assignments(student_id, course_id)

        lessons_by_module = {}
        for lesson in lessons:
            lessons_by_module.setdefault(lesson["id_module"], []).append(
                {**_lesson_payload(lesson), "assignments": []}
            )

        for assignment in assignments:
            lesson_id = assignment["id_lesson"]
            for module_lessons in lessons_by_module.values():
                for lesson in module_lessons:
                    if lesson["id"] == lesson_id:
                        lesson["assignments"].append(_assignment_payload(assignment))

        module_payload = []
        for module in modules:
            module_payload.append(
                {
                    "id": module["id_module"],
                    "title": module["title"],
                    "goal": module["goal"],
                    "lessons": lessons_by_module.get(module["id_module"], []),
                }
            )

        total = len(assignments)
        completed = sum(1 for a in assignments if a.get("status_name"))
        progress = round(completed * 100 / total, 1) if total else 0

        return Response(
            {
                "id": course["id_course"],
                "title": course["title"],
                "description": course["description"],
                "progress_percent": progress,
                "modules": module_payload,
            }
        )


class TeacherProfileView(APIView):
    permission_classes = [IsTeacher]

    def get(self, request):
        profile = queries.get_teacher_profile(request.user.teacher_id)
        if not profile:
            return Response({"detail": "Не найден"}, status=status.HTTP_404_NOT_FOUND)

        return Response(
            {
                "id": profile["id_service_number"],
                "username": profile["username"].strip(),
                "full_name": _full_name_from_row(profile),
                "phone": profile.get("phone"),
                "email": profile.get("email"),
                "birth_date": profile["birth_date"].isoformat()
                if profile.get("birth_date")
                else None,
                "hire_date": profile["hire_date"].isoformat()
                if profile.get("hire_date")
                else None,
            }
        )


class TeacherGroupsView(APIView):
    permission_classes = [IsTeacher]

    def get(self, request):
        try:
            rows = queries.get_teacher_groups(request.user.teacher_id)
            return Response([serialize_teacher_group_row(row) for row in rows])
        except Exception as exc:
            return _api_error(exc, "teacher-groups")


class TeacherScheduleView(APIView):
    permission_classes = [IsTeacher]

    def get(self, request):
        try:
            rows = queries.get_teacher_schedule_all_groups(request.user.teacher_id)
            payload = []
            for row in rows:
                payload.append(
                    {
                        "id_class": row["id_class"],
                        "group_name": row["id_group_name"],
                        "course_id": row["id_course"],
                        "course_title": row["course_title"],
                        "lesson_title": row["lesson_title"],
                        "class_date": row["class_date"].isoformat()
                        if row.get("class_date")
                        else None,
                        "class_time": str(row["class_time"])[:5]
                        if row.get("class_time")
                        else None,
                        "class_status": row.get("class_status"),
                        "location": format_location(
                            row.get("branch_address"), row.get("room_number")
                        ),
                    }
                )
            return Response(payload)
        except Exception as exc:
            return _api_error(exc, "teacher-schedule")


class TeacherGroupAnalyticsView(APIView):
    permission_classes = [IsTeacher]

    def get(self, request, group_name):
        group_name = unquote(group_name)
        if not queries.teacher_owns_group(request.user.teacher_id, group_name):
            return Response({"detail": "Группа не найдена"}, status=status.HTTP_404_NOT_FOUND)
        try:
            attendance, homework, lagging = queries.get_group_analytics(
                request.user.teacher_id, group_name
            )
            total_classes = int(attendance.get("total_classes") or 0)
            present_count = int(attendance.get("present_count") or 0)
            attendance_percent = (
                round((present_count * 100.0) / total_classes, 1) if total_classes else 0
            )

            total_assignments = int(homework.get("total_assignments") or 0)
            done_assignments = int(homework.get("done_assignments") or 0)
            homework_percent = (
                round((done_assignments * 100.0) / total_assignments, 1)
                if total_assignments
                else 0
            )

            lagging_payload = [
                {
                    "id": row["id_student"],
                    "full_name": _full_name_from_row(row),
                    "progress_percent": float(row.get("progress_percent") or 0),
                }
                for row in lagging
            ]
            return Response(
                {
                    "group_name": group_name,
                    "attendance": {
                        "total_classes": total_classes,
                        "present_count": present_count,
                        "percent": attendance_percent,
                    },
                    "homework": {
                        "total_assignments": total_assignments,
                        "done_assignments": done_assignments,
                        "percent": homework_percent,
                    },
                    "lagging_students": lagging_payload,
                }
            )
        except Exception as exc:
            return _api_error(exc, "teacher-group-analytics")


class TeacherGroupStudentsView(APIView):
    permission_classes = [IsTeacher]

    def get(self, request, group_name):
        group_name = unquote(group_name)
        if not queries.teacher_owns_group(request.user.teacher_id, group_name):
            return Response({"detail": "Группа не найдена"}, status=status.HTTP_404_NOT_FOUND)

        try:
            teacher_id = request.user.teacher_id
            rows = queries.get_group_students(teacher_id, group_name)
            group_rows = queries.get_teacher_groups(teacher_id)
            group_info = next(
                (g for g in group_rows if g["id_group_name"] == group_name), None
            )
            payload = {
                "group_name": group_name,
                "students": [serialize_group_student_row(row) for row in rows],
            }
            if group_info:
                payload["course_id"] = group_info["id_course"]
                payload["course_title"] = group_info["course_title"]
            return Response(payload)
        except Exception as exc:
            return _api_error(exc, "group-students")


class TeacherStudentDetailView(APIView):
    permission_classes = [IsTeacher]

    def get(self, request, student_id):
        teacher_id = request.user.teacher_id
        profile = queries.get_student_detail_for_teacher(teacher_id, student_id)
        if not profile:
            return Response({"detail": "Ученик не найден"}, status=status.HTTP_404_NOT_FOUND)

        try:
            # Раз преподаватель открыл страницу ученика — считаем решения просмотренными
            try:
                queries.mark_student_submissions_viewed_by_teacher(teacher_id, student_id)
            except Exception:
                pass
            groups = queries.get_student_groups_for_teacher(teacher_id, student_id)
            attendance = queries.get_student_attendance_for_teacher(teacher_id, student_id)
            assignments = queries.get_student_assignments_for_teacher(
                teacher_id, student_id
            )
            statuses = queries.get_assignment_result_statuses()
        except Exception as exc:
            return _api_error(exc, "student-detail")

        return Response(
            {
                "id": profile["id_student"],
                "username": profile["username"].strip(),
                "full_name": _full_name_from_row(profile),
                "birth_date": profile["birth_date"].isoformat()
                if profile.get("birth_date")
                else None,
                "admission_date": profile["admission_date"].isoformat()
                if profile.get("admission_date")
                else None,
                "phone": profile.get("phone"),
                "groups": [
                    {
                        "name": g["id_group_name"],
                        "course_id": g["id_course"],
                        "course_title": g["course_title"],
                        "week_day": g.get("week_day"),
                        "class_time": str(g["class_time"])[:5]
                        if g.get("class_time")
                        else None,
                        "enrollment_date": g["enrollment_date"].isoformat()
                        if g.get("enrollment_date")
                        else None,
                    }
                    for g in groups
                ],
                "attendance": [
                    {
                        "class_date": a["class_date"].isoformat(),
                        "class_time": str(a["class_time"])[:5]
                        if a.get("class_time")
                        else None,
                        "course_title": a["course_title"],
                        "lesson_title": a["lesson_title"],
                        "status": a["attendance_status"],
                    }
                    for a in attendance
                ],
                "assignments": [
                    {
                        **_assignment_payload(
                            {
                                "id_assignment": a["id_assignment"],
                                "title": a["assignment_title"],
                                "description": a.get("description"),
                                "status_name": a.get("status_name"),
                                "id_assignment_result_status": a.get(
                                    "id_assignment_result_status"
                                ),
                                "comment": a.get("comment"),
                                "submission_text": a.get("submission_text"),
                                "submission_files": a.get("submission_files"),
                                "submission_saved_at": a.get("submission_saved_at"),
                                "submission_viewed_by_teacher_at": a.get(
                                    "submission_viewed_by_teacher_at"
                                ),
                            }
                        ),
                        "lesson_title": a["lesson_title"],
                        "course_title": a["course_title"],
                        "comment_updated_at": a.get("comment_updated_at").isoformat()
                        if a.get("comment_updated_at")
                        else None,
                        "comment_viewed_by_student_at": a.get(
                            "comment_viewed_by_student_at"
                        ).isoformat()
                        if a.get("comment_viewed_by_student_at")
                        else None,
                    }
                    for a in assignments
                ],
                "assignment_statuses": [
                    {
                        "id": s["id_assignment_result_status"],
                        "name": s["status_name"],
                    }
                    for s in statuses
                ],
            }
        )


class TeacherCourseDetailView(APIView):
    permission_classes = [IsTeacher]

    def get(self, request, course_id):
        teacher_id = request.user.teacher_id
        if not queries.teacher_has_course(teacher_id, course_id):
            return Response({"detail": "Курс не найден"}, status=status.HTTP_404_NOT_FOUND)

        try:
            course = queries.get_teacher_course_detail(teacher_id, course_id)
            modules = queries.get_course_modules_by_course(course_id)
            lessons = queries.get_course_lessons_by_course(course_id)
            assignments = queries.get_course_assignments_for_teacher(
                teacher_id, course_id
            )

            lessons_by_module = {}
            for lesson in lessons:
                lessons_by_module.setdefault(lesson["id_module"], []).append(
                    {**_lesson_payload(lesson), "assignments": []}
                )

            for assignment in assignments:
                lesson_id = assignment["id_lesson"]
                for module_lessons in lessons_by_module.values():
                    for lesson in module_lessons:
                        if lesson["id"] == lesson_id:
                            lesson["assignments"].append(
                                {
                                    "id": assignment["id_assignment"],
                                    "title": assignment["title"],
                                    "description": assignment["description"],
                                }
                            )

            module_payload = [
                {
                    "id": module["id_module"],
                    "title": module["title"],
                    "goal": module["goal"],
                    "lessons": lessons_by_module.get(module["id_module"], []),
                }
                for module in modules
            ]

            return Response(
                {
                    "id": course["id_course"],
                    "title": course["title"],
                    "description": course["description"],
                    "modules": module_payload,
                }
            )
        except Exception as exc:
            return _api_error(exc, "teacher-course-detail")


class StudentAssignmentSubmissionView(APIView):
    permission_classes = [IsStudent]

    def patch(self, request, assignment_id):
        student_id = request.user.student_id
        if not queries.student_can_access_assignment(student_id, assignment_id):
            return Response({"detail": "Задание не найдено"}, status=status.HTTP_404_NOT_FOUND)

        text = request.data.get("text")
        if text is not None and not isinstance(text, str):
            return Response(
                {"detail": "Некорректный текст решения"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with transaction.atomic():
                queries.upsert_assignment_submission(
                    student_id,
                    assignment_id,
                    text=text.strip() if isinstance(text, str) else text,
                    preserve_files=True,
                )
            row = queries.get_assignment_submission(student_id, assignment_id)
            return Response(
                {
                    "submission": _submission_payload(row)
                    or {"text": text, "files": None, "file_url": None, "saved_at": None, "viewed_by_teacher_at": None}
                }
            )
        except Exception as exc:
            return _api_error(exc, "assignment-submission-update")

    def post(self, request, assignment_id):
        student_id = request.user.student_id
        if not queries.student_can_access_assignment(student_id, assignment_id):
            return Response({"detail": "Задание не найдено"}, status=status.HTTP_404_NOT_FOUND)

        upload = request.FILES.get("file")
        if not upload:
            return Response(
                {"detail": "Файл не передан"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            submission_dir = Path(settings.MEDIA_ROOT) / "submissions"
            submission_dir.mkdir(parents=True, exist_ok=True)

            safe_name = Path(upload.name).name
            stored_name = f"student_{student_id}_assignment_{assignment_id}_{safe_name}"
            destination = submission_dir / stored_name

            with destination.open("wb+") as dest:
                for chunk in upload.chunks():
                    dest.write(chunk)

            relative_path = f"submissions/{stored_name}".replace("\\", "/")
            existing = queries.get_assignment_submission(student_id, assignment_id)
            with transaction.atomic():
                queries.upsert_assignment_submission(
                    student_id,
                    assignment_id,
                    text=existing["text"] if existing else None,
                    files=relative_path,
                )

            row = queries.get_assignment_submission(student_id, assignment_id)
            payload = _submission_payload(row) or {}
            payload["file_name"] = safe_name
            payload.setdefault("saved_at", None)
            payload.setdefault("viewed_by_teacher_at", None)
            return Response({"submission": payload})
        except Exception as exc:
            return _api_error(exc, "assignment-submission-file")


class TeacherAssignmentStatusView(APIView):
    permission_classes = [IsTeacher]

    def patch(self, request, student_id, assignment_id):
        teacher_id = request.user.teacher_id
        if not queries.teacher_has_student(teacher_id, student_id):
            return Response({"detail": "Ученик не найден"}, status=status.HTTP_404_NOT_FOUND)
        if not queries.teacher_can_access_assignment(
            teacher_id, student_id, assignment_id
        ):
            return Response({"detail": "Задание не найдено"}, status=status.HTTP_404_NOT_FOUND)

        status_id = request.data.get("status_id")
        has_comment = "comment" in request.data
        comment = request.data.get("comment") if has_comment else None
        statuses = queries.get_assignment_result_statuses()

        try:
            if status_id is None or status_id == "":
                if has_comment:
                    existing = queries.get_assignment_result(student_id, assignment_id)
                    if not existing and (comment is None or comment == ""):
                        return Response(
                            {"status": "Не сдано", "status_id": None, "comment": None}
                        )
                    if not existing:
                        if not statuses:
                            return Response(
                                {"detail": "Нет доступных статусов"},
                                status=status.HTTP_400_BAD_REQUEST,
                            )
                        status_id = statuses[0]["id_assignment_result_status"]
                        status_row = statuses[0]
                        with transaction.atomic():
                            queries.upsert_assignment_result(
                                student_id, assignment_id, status_id, comment
                            )
                        return Response(
                            {
                                "status": status_row["status_name"],
                                "status_id": status_id,
                                "comment": comment,
                            }
                        )

                    with transaction.atomic():
                        queries.update_assignment_comment(
                            student_id, assignment_id, comment
                        )
                    return Response(
                        {
                            "status": existing["status_name"] or "Не сдано",
                            "status_id": existing["id_assignment_result_status"],
                            "comment": comment,
                        }
                    )

                queries.delete_assignment_result(student_id, assignment_id)
                return Response({"status": "Не сдано", "status_id": None, "comment": None})

            status_id = int(status_id)
            status_row = next(
                (s for s in statuses if s["id_assignment_result_status"] == status_id),
                None,
            )
            if not status_row:
                return Response(
                    {"detail": "Некорректный статус"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            with transaction.atomic():
                queries.upsert_assignment_result(
                    student_id,
                    assignment_id,
                    status_id,
                    comment if has_comment else None,
                    preserve_comment=not has_comment,
                )

            result = queries.get_assignment_result(student_id, assignment_id)
            return Response(
                {
                    "status": status_row["status_name"],
                    "status_id": status_id,
                    "comment": result["comment"] if result else comment,
                }
            )
        except (TypeError, ValueError):
            return Response(
                {"detail": "Некорректный статус"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as exc:
            return _api_error(exc, "assignment-status-update")


class TeacherLessonFileUploadView(APIView):
    permission_classes = [IsTeacher]

    def post(self, request, lesson_id):
        teacher_id = request.user.teacher_id
        if not queries.teacher_can_edit_lesson(teacher_id, lesson_id):
            return Response({"detail": "Урок не найден"}, status=status.HTTP_404_NOT_FOUND)

        upload = request.FILES.get("file")
        if not upload:
            return Response(
                {"detail": "Файл не передан"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            lesson_dir = Path(settings.MEDIA_ROOT) / "lessons"
            lesson_dir.mkdir(parents=True, exist_ok=True)

            safe_name = Path(upload.name).name
            stored_name = f"lesson_{lesson_id}_{safe_name}"
            destination = lesson_dir / stored_name

            with destination.open("wb+") as dest:
                for chunk in upload.chunks():
                    dest.write(chunk)

            relative_path = f"lessons/{stored_name}".replace("\\", "/")
            queries.update_lesson_files(lesson_id, relative_path)

            return Response(
                {
                    "files": relative_path,
                    "file_url": _media_url(relative_path),
                    "file_name": safe_name,
                }
            )
        except Exception as exc:
            return _api_error(exc, "lesson-file-upload")


class TeacherGroupClassesView(APIView):
    permission_classes = [IsTeacher]

    def get(self, request, group_name):
        group_name = unquote(group_name)
        teacher_id = request.user.teacher_id
        if not queries.teacher_owns_group(teacher_id, group_name):
            return Response({"detail": "Группа не найдена"}, status=status.HTTP_404_NOT_FOUND)

        try:
            classes = queries.get_group_classes(teacher_id, group_name)
            return Response(
                [
                    {
                        "id": row["id_class"],
                        "class_date": row["class_date"].isoformat(),
                        "class_time": str(row["class_time"])[:5]
                        if row.get("class_time")
                        else None,
                        "lesson_title": row["lesson_title"],
                        "class_status": row.get("class_status"),
                    }
                    for row in classes
                ]
            )
        except Exception as exc:
            return _api_error(exc, "group-classes")


class TeacherClassAttendanceView(APIView):
    permission_classes = [IsTeacher]

    def get(self, request, group_name, class_id):
        group_name = unquote(group_name)
        teacher_id = request.user.teacher_id
        if not queries.teacher_owns_class(teacher_id, group_name, class_id):
            return Response({"detail": "Занятие не найдено"}, status=status.HTTP_404_NOT_FOUND)

        try:
            rows = queries.get_class_attendance(teacher_id, group_name, class_id)
            statuses = queries.get_attendance_statuses()
            return Response(
                {
                    "class_id": class_id,
                    "group_name": group_name,
                    "students": [
                        {
                            "id": row["id_student"],
                            "full_name": _full_name_from_row(row),
                            "status_id": row.get("id_attendance_status"),
                            "status": row.get("status_name"),
                        }
                        for row in rows
                    ],
                    "attendance_statuses": [
                        {
                            "id": s["id_attendance_status"],
                            "name": s["status_name"],
                        }
                        for s in statuses
                    ],
                }
            )
        except Exception as exc:
            return _api_error(exc, "class-attendance")

    def patch(self, request, group_name, class_id):
        group_name = unquote(group_name)
        teacher_id = request.user.teacher_id
        if not queries.teacher_owns_class(teacher_id, group_name, class_id):
            return Response({"detail": "Занятие не найдено"}, status=status.HTTP_404_NOT_FOUND)

        student_id = request.data.get("student_id")
        status_id = request.data.get("status_id")

        if student_id is None or status_id is None:
            return Response(
                {"detail": "Укажите student_id и status_id"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            student_id = int(student_id)
            status_id = int(status_id)
        except (TypeError, ValueError):
            return Response(
                {"detail": "Некорректные данные"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        statuses = queries.get_attendance_statuses()
        status_row = next(
            (s for s in statuses if s["id_attendance_status"] == status_id),
            None,
        )
        if not status_row:
            return Response(
                {"detail": "Некорректный статус"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        enrolled = queries.get_class_attendance(teacher_id, group_name, class_id)
        if not any(row["id_student"] == student_id for row in enrolled):
            return Response(
                {"detail": "Ученик не в этой группе"},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            with transaction.atomic():
                queries.upsert_attendance(student_id, class_id, status_id)

            return Response(
                {
                    "student_id": student_id,
                    "status_id": status_id,
                    "status": status_row["status_name"],
                }
            )
        except Exception as exc:
            return _api_error(exc, "class-attendance-update")
