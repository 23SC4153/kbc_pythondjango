from django.conf import settings
from django.db import models


class Teacher(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="teacher_profile",
    )
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    department = models.CharField(max_length=150, blank=True)
    hired_at = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["last_name", "first_name"]
        db_table = "students_teacher"

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
