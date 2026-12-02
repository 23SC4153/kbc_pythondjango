from django.contrib.auth.models import AbstractUser
from django.db import models


class Roles(models.TextChoices):
    ADMIN = "admin", "Administrator"
    TEACHER = "teacher", "Teacher"
    STUDENT = "student", "Student"


class User(AbstractUser):
    role = models.CharField(
        max_length=20,
        choices=Roles.choices,
        default=Roles.STUDENT,
    )

    class Meta:
        ordering = ["role", "username"]

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    @property
    def is_admin_role(self):
        return self.role == Roles.ADMIN

    @property
    def is_teacher_role(self):
        return self.role == Roles.TEACHER

    @property
    def is_student_role(self):
        return self.role == Roles.STUDENT

    @property
    def can_manage_academics(self):
        return self.role in (Roles.ADMIN, Roles.TEACHER)

    @property
    def can_manage_students(self):
        return self.role == Roles.ADMIN

    @property
    def display_name(self):
        full = self.get_full_name()
        return full or self.username
