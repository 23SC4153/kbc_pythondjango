import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from accounts.models import Roles
from accounts.services import ensure_account
from students.models import Student
from teachers.models import Teacher


class Command(BaseCommand):
    help = (
        "Create login accounts (admin / teacher / student roles) for every "
        "student and teacher record. Safe to run more than once."
    )

    def handle(self, *args, **options):
        User = get_user_model()

        admin_username = os.getenv("SEED_ADMIN_USERNAME", "admin")
        admin_password = os.getenv("SEED_ADMIN_PASSWORD", "admin123")
        member_password = os.getenv("SEED_MEMBER_PASSWORD", "password123")

        admin, created = User.objects.get_or_create(
            username=admin_username,
            defaults={
                "email": os.getenv("SEED_ADMIN_EMAIL", "admin@example.com"),
                "role": Roles.ADMIN,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin.set_password(admin_password)
            admin.save()
        else:
            admin.role = Roles.ADMIN
            admin.is_staff = True
            admin.is_superuser = True
            admin.save()

        teacher_count = 0
        for teacher in Teacher.objects.select_related("user"):
            _, created = ensure_account(
                email=teacher.email,
                role=Roles.TEACHER,
                first_name=teacher.first_name,
                last_name=teacher.last_name,
                password=member_password,
                link=teacher,
            )
            teacher_count += int(created)

        student_count = 0
        for student in Student.objects.select_related("user"):
            _, created = ensure_account(
                email=student.email,
                role=Roles.STUDENT,
                first_name=student.first_name,
                last_name=student.last_name,
                password=member_password,
                link=student,
            )
            student_count += int(created)

        self.stdout.write(
            self.style.SUCCESS(
                f"Accounts ready. {teacher_count} teacher login(s) and "
                f"{student_count} student login(s) created."
            )
        )
        self.stdout.write(
            "Admin   -> username: {u} / password: {p}".format(u=admin_username, p=admin_password)
        )
        self.stdout.write(
            "Teachers/students -> username: their email / password: {p}".format(
                p=member_password
            )
        )
        self.stdout.write(
            "Passwords can be changed with SEED_* / DEFAULT_ACCOUNT_PASSWORD in .env"
        )
