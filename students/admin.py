from django.contrib import admin

from .models import Enrollment, Program, Student, Subject, Teacher


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "email", "course", "date_of_birth")
    search_fields = ("first_name", "last_name", "email", "course")


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "duration_years", "created_at")
    search_fields = ("code", "name", "description")


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "email", "department", "hired_at")
    search_fields = ("first_name", "last_name", "email", "department")


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "program", "created_at")
    search_fields = ("code", "name", "program__name", "program__code")
    list_filter = ("program",)
    filter_horizontal = ("teachers",)


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "subject", "enrolled_at")
    search_fields = ("student__first_name", "student__last_name", "subject__name", "subject__code")
    list_filter = ("subject__program", "enrolled_at")
