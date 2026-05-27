from rest_framework.permissions import BasePermission


class IsStudent(BasePermission):
    def has_permission(self, request, view):
        return hasattr(request.user, "student_id")


class IsTeacher(BasePermission):
    def has_permission(self, request, view):
        return hasattr(request.user, "teacher_id")


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return hasattr(request.user, "admin_id")
