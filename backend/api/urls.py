from django.urls import path

from api import admin_views, views

urlpatterns = [
    path("auth/login/", views.LoginView.as_view(), name="login"),
    path("auth/logout/", views.LogoutView.as_view(), name="logout"),
    path("student/me/", views.StudentProfileView.as_view(), name="student-me"),
    path("student/courses/", views.StudentCoursesView.as_view(), name="student-courses"),
    path("student/schedule/", views.StudentScheduleView.as_view(), name="student-schedule"),
    path("student/courses/<int:course_id>/", views.CourseDetailView.as_view(), name="course-detail"),
    path(
        "student/assignments/<int:assignment_id>/submission/",
        views.StudentAssignmentSubmissionView.as_view(),
        name="student-assignment-submission",
    ),
    path("teacher/me/", views.TeacherProfileView.as_view(), name="teacher-me"),
    path("teacher/groups/", views.TeacherGroupsView.as_view(), name="teacher-groups"),
    path("teacher/schedule/", views.TeacherScheduleView.as_view(), name="teacher-schedule"),
    path(
        "teacher/groups/<path:group_name>/analytics/",
        views.TeacherGroupAnalyticsView.as_view(),
        name="teacher-group-analytics",
    ),
    path(
        "teacher/groups/<path:group_name>/students/",
        views.TeacherGroupStudentsView.as_view(),
        name="teacher-group-students",
    ),
    path(
        "teacher/groups/<path:group_name>/classes/",
        views.TeacherGroupClassesView.as_view(),
        name="teacher-group-classes",
    ),
    path(
        "teacher/groups/<path:group_name>/classes/<int:class_id>/attendance/",
        views.TeacherClassAttendanceView.as_view(),
        name="teacher-class-attendance",
    ),
    path(
        "teacher/students/<int:student_id>/",
        views.TeacherStudentDetailView.as_view(),
        name="teacher-student-detail",
    ),
    path(
        "teacher/courses/<int:course_id>/",
        views.TeacherCourseDetailView.as_view(),
        name="teacher-course-detail",
    ),
    path(
        "teacher/students/<int:student_id>/assignments/<int:assignment_id>/status/",
        views.TeacherAssignmentStatusView.as_view(),
        name="teacher-assignment-status",
    ),
    path(
        "teacher/lessons/<int:lesson_id>/file/",
        views.TeacherLessonFileUploadView.as_view(),
        name="teacher-lesson-file",
    ),
    path("admin/lookups/", admin_views.AdminLookupsView.as_view(), name="admin-lookups"),
    path("admin/students/", admin_views.AdminStudentListCreateView.as_view(), name="admin-students"),
    path(
        "admin/students/<int:student_id>/",
        admin_views.AdminStudentDetailView.as_view(),
        name="admin-student-detail",
    ),
    path("admin/teachers/", admin_views.AdminTeacherListCreateView.as_view(), name="admin-teachers"),
    path(
        "admin/teachers/<int:teacher_id>/",
        admin_views.AdminTeacherDetailView.as_view(),
        name="admin-teacher-detail",
    ),
    path("admin/courses/", admin_views.AdminCourseListCreateView.as_view(), name="admin-courses"),
    path(
        "admin/courses/<int:course_id>/",
        admin_views.AdminCourseDetailView.as_view(),
        name="admin-course-detail",
    ),
    path("admin/groups/", admin_views.AdminGroupListCreateView.as_view(), name="admin-groups"),
    path(
        "admin/groups/<path:group_name>/",
        admin_views.AdminGroupDetailView.as_view(),
        name="admin-group-detail",
    ),
    path(
        "admin/enrollments/",
        admin_views.AdminEnrollmentListCreateView.as_view(),
        name="admin-enrollments",
    ),
    path(
        "admin/enrollments/<int:enrollment_id>/",
        admin_views.AdminEnrollmentDetailView.as_view(),
        name="admin-enrollment-detail",
    ),
]
