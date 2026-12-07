from django.urls import path

from . import views


urlpatterns = [
    path("", views.welcome, name="welcome"),
    path("about/", views.about, name="about"),
    path("students/", views.student_list, name="student_list"),
    path("students/add/", views.student_create, name="student_create"),
    path("students/<int:pk>/", views.student_detail, name="student_detail"),
    path("students/<int:pk>/edit/", views.student_update, name="student_update"),
    path("students/<int:pk>/delete/", views.student_delete, name="student_delete"),
    path("programs/", views.program_list, name="program_list"),
    path("programs/add/", views.program_create, name="program_create"),
    path("programs/<int:pk>/", views.program_detail, name="program_detail"),
    path("programs/<int:pk>/edit/", views.program_update, name="program_update"),
    path("programs/<int:pk>/delete/", views.program_delete, name="program_delete"),
    path("teachers/", views.teacher_list, name="teacher_list"),
    path("teachers/add/", views.teacher_create, name="teacher_create"),
    path("teachers/<int:pk>/", views.teacher_detail, name="teacher_detail"),
    path("teachers/<int:pk>/edit/", views.teacher_update, name="teacher_update"),
    path("teachers/<int:pk>/delete/", views.teacher_delete, name="teacher_delete"),
    path("subjects/", views.subject_list, name="subject_list"),
    path("subjects/add/", views.subject_create, name="subject_create"),
    path("subjects/<int:pk>/", views.subject_detail, name="subject_detail"),
    path("subjects/<int:pk>/edit/", views.subject_update, name="subject_update"),
    path("subjects/<int:pk>/delete/", views.subject_delete, name="subject_delete"),
    path("enrollments/", views.enrollment_list, name="enrollment_list"),
    path(
        "enrollments/students/<int:student_pk>/",
        views.enrollment_student_detail,
        name="enrollment_student_detail",
    ),
    path(
        "enrollments/students/<int:student_pk>/edit/",
        views.enrollment_student_edit,
        name="enrollment_student_edit",
    ),
    path(
        "enrollments/students/<int:student_pk>/unenroll/",
        views.enrollment_student_unenroll,
        name="enrollment_student_unenroll",
    ),
    path("enrollments/<int:pk>/delete/", views.enrollment_delete, name="enrollment_delete"),
    path("enroll/", views.enroll_subjects, name="enroll_subjects"),
    path("my-subjects/", views.my_subjects, name="my_subjects"),
    path("my-registration/edit/", views.my_registration_edit, name="my_registration_edit"),
    path(
        "my-registration/unenroll/",
        views.my_registration_unenroll,
        name="my_registration_unenroll",
    ),
    path("my-subjects/<int:pk>/drop/", views.my_enrollment_delete, name="my_enrollment_delete"),
]
