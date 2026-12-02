from datetime import date

from django.core.management.base import BaseCommand

from accounts.models import Roles
from accounts.services import ensure_account
from students.models import Student


SAMPLE_STUDENTS = [
    {
        "first_name": "Juan",
        "last_name": "Dela Cruz",
        "email": "juan.delacruz@example.com",
        "course": "Computer Science",
        "date_of_birth": date(2004, 5, 12),
    },
    {
        "first_name": "Maria",
        "last_name": "Santos",
        "email": "maria.santos@example.com",
        "course": "Information Technology",
        "date_of_birth": date(2003, 9, 28),
    },
    {
        "first_name": "Alex",
        "last_name": "Reyes",
        "email": "alex.reyes@example.com",
        "course": "Business Administration",
        "date_of_birth": date(2005, 1, 7),
    },
    {
        "first_name": "Sofia",
        "last_name": "Cruz",
        "email": "sofia.cruz@example.com",
        "course": "Nursing",
        "date_of_birth": date(2004, 11, 3),
    },
    {
        "first_name": "Liam",
        "last_name": "Garcia",
        "email": "liam.garcia@example.com",
        "course": "Electrical Engineering",
        "date_of_birth": date(2003, 7, 19),
    },
    {
        "first_name": "Emma",
        "last_name": "Bautista",
        "email": "emma.bautista@example.com",
        "course": "Accountancy",
        "date_of_birth": date(2005, 3, 25),
    },
    {
        "first_name": "Noah",
        "last_name": "Mendoza",
        "email": "noah.mendoza@example.com",
        "course": "Computer Science",
        "date_of_birth": date(2004, 2, 14),
    },
    {
        "first_name": "Isabella",
        "last_name": "Flores",
        "email": "isabella.flores@example.com",
        "course": "Information Technology",
        "date_of_birth": date(2003, 12, 9),
    },
    {
        "first_name": "Ethan",
        "last_name": "Aquino",
        "email": "ethan.aquino@example.com",
        "course": "Mechanical Engineering",
        "date_of_birth": date(2005, 6, 30),
    },
    {
        "first_name": "Mia",
        "last_name": "Villanueva",
        "email": "mia.villanueva@example.com",
        "course": "Business Administration",
        "date_of_birth": date(2004, 8, 21),
    },
    {
        "first_name": "Lucas",
        "last_name": "Hernandez",
        "email": "lucas.hernandez@example.com",
        "course": "Nursing",
        "date_of_birth": date(2003, 4, 11),
    },
]


class Command(BaseCommand):
    help = "Create sample students without duplicating existing records."

    def handle(self, *args, **options):
        created_count = 0
        for student_data in SAMPLE_STUDENTS:
            student, created = Student.objects.get_or_create(
                email=student_data["email"],
                defaults=student_data,
            )
            created_count += int(created)
            ensure_account(
                email=student.email,
                role=Roles.STUDENT,
                first_name=student.first_name,
                last_name=student.last_name,
                link=student,
            )

        self.stdout.write(
            self.style.SUCCESS(f"Sample data ready. Added {created_count} student(s).")
        )
