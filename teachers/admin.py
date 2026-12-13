from django.contrib import admin

from .models import Teacher


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "email", "department", "hired_at")
    search_fields = ("first_name", "last_name", "email", "department")
