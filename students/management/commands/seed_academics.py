from django.core.management.base import BaseCommand

from accounts.models import Roles
from accounts.services import ensure_account
from students.models import Program, Subject
from teachers.models import Teacher


SAMPLE_PROGRAMS = [
    {"name": "Computer Science", "code": "BSC-CS", "description": "Foundations of computing, software, and systems.", "duration_years": 4},
    {"name": "Information Technology", "code": "BSIT", "description": "Applied technology, networks, and enterprise systems.", "duration_years": 4},
    {"name": "Business Administration", "code": "BSBA", "description": "Management, marketing, and business operations.", "duration_years": 4},
    {"name": "Nursing", "code": "BSN", "description": "Clinical care, health sciences, and patient practice.", "duration_years": 4},
    {"name": "Electrical Engineering", "code": "BSEE", "description": "Circuits, power systems, and electronics.", "duration_years": 4},
    {"name": "Mechanical Engineering", "code": "BSME", "description": "Thermodynamics, design, and manufacturing.", "duration_years": 4},
    {"name": "Accountancy", "code": "BSA", "description": "Financial reporting, auditing, and taxation.", "duration_years": 4},
    {"name": "Education", "code": "BSED", "description": "Teaching methods, curriculum, and pedagogy.", "duration_years": 4},
    {"name": "Psychology", "code": "BSPSY", "description": "Human behavior, research, and counseling.", "duration_years": 4},
    {"name": "Communication Arts", "code": "BACOM", "description": "Media, journalism, and strategic communication.", "duration_years": 4},
]

SAMPLE_TEACHERS = [
    {"first_name": "Ana", "last_name": "Reyes", "email": "ana.reyes@example.com", "department": "Computer Science"},
    {"first_name": "Ben", "last_name": "Cruz", "email": "ben.cruz@example.com", "department": "Information Technology"},
    {"first_name": "Carla", "last_name": "Santos", "email": "carla.santos@example.com", "department": "Business"},
    {"first_name": "Diego", "last_name": "Lopez", "email": "diego.lopez@example.com", "department": "Nursing"},
    {"first_name": "Elena", "last_name": "Garcia", "email": "elena.garcia@example.com", "department": "Engineering"},
    {"first_name": "Francis", "last_name": "Tan", "email": "francis.tan@example.com", "department": "Engineering"},
    {"first_name": "Grace", "last_name": "Lim", "email": "grace.lim@example.com", "department": "Accountancy"},
    {"first_name": "Henry", "last_name": "Ng", "email": "henry.ng@example.com", "department": "Education"},
    {"first_name": "Irene", "last_name": "Valdez", "email": "irene.valdez@example.com", "department": "Psychology"},
    {"first_name": "James", "last_name": "Torres", "email": "james.torres@example.com", "department": "Communication Arts"},
]

# (subject code, subject name, program code, teacher emails)
SAMPLE_SUBJECTS = [
    ("CS101", "Introduction to Programming", "BSC-CS", ["ana.reyes@example.com"]),
    ("CS201", "Data Structures and Algorithms", "BSC-CS", ["ana.reyes@example.com", "ben.cruz@example.com"]),
    ("IT110", "Networking Fundamentals", "BSIT", ["ben.cruz@example.com"]),
    ("BA120", "Principles of Management", "BSBA", ["carla.santos@example.com"]),
    ("NU130", "Fundamentals of Nursing", "BSN", ["diego.lopez@example.com"]),
    ("EE140", "Circuit Theory", "BSEE", ["elena.garcia@example.com"]),
    ("ME150", "Engineering Mechanics", "BSME", ["francis.tan@example.com"]),
    ("AC160", "Financial Accounting", "BSA", ["grace.lim@example.com"]),
    ("ED170", "Foundations of Education", "BSED", ["henry.ng@example.com"]),
    ("PS180", "General Psychology", "BSPSY", ["irene.valdez@example.com", "james.torres@example.com"]),
]


class Command(BaseCommand):
    help = "Create sample programs, teachers, and subjects without duplicating existing records."

    def handle(self, *args, **options):
        program_count = 0
        for program_data in SAMPLE_PROGRAMS:
            _, created = Program.objects.get_or_create(
                code=program_data["code"],
                defaults=program_data,
            )
            program_count += int(created)

        teacher_count = 0
        for teacher_data in SAMPLE_TEACHERS:
            teacher, created = Teacher.objects.get_or_create(
                email=teacher_data["email"],
                defaults=teacher_data,
            )
            teacher_count += int(created)
            ensure_account(
                email=teacher.email,
                role=Roles.TEACHER,
                first_name=teacher.first_name,
                last_name=teacher.last_name,
                link=teacher,
            )

        subject_count = 0
        for code, name, program_code, teacher_emails in SAMPLE_SUBJECTS:
            subject, created = Subject.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "program": Program.objects.get(code=program_code),
                },
            )
            if created:
                subject_count += 1
            subject.teachers.set(
                Teacher.objects.filter(email__in=teacher_emails)
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Sample data ready. Added {program_count} program(s), "
                f"{teacher_count} teacher(s), {subject_count} subject(s)."
            )
        )
