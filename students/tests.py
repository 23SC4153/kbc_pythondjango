from django import forms
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.forms import StudentSignUpForm
from accounts.models import Roles
from .forms import StudentForm
from teachers.models import Teacher

from .models import Enrollment, Program, Student, Subject

User = get_user_model()
PASSWORD = "S3cret-pass"


def make_user(role, username, **kwargs):
    return User.objects.create_user(
        username=username, password=PASSWORD, role=role, **kwargs
    )


class BaseAcademicsMixin:
    @classmethod
    def setUpTestData(cls):
        cls.program = Program.objects.create(name="Computing", code="COMP")
        cls.other_program = Program.objects.create(name="Nursing", code="NURS")
        cls.subject = Subject.objects.create(
            name="Algorithms", code="COMP101", program=cls.program
        )
        cls.subject_2 = Subject.objects.create(
            name="Databases", code="COMP102", program=cls.program
        )
        cls.nursing_subject = Subject.objects.create(
            name="Anatomy", code="NURS101", program=cls.other_program
        )

        cls.admin_user = make_user(
            Roles.ADMIN, "admin@example.com", is_staff=True, is_superuser=True
        )

        cls.teacher_record = Teacher.objects.create(
            first_name="Ana",
            last_name="Reyes",
            email="ana@example.com",
            department="Computer Science",
        )
        cls.teacher_user = make_user(Roles.TEACHER, "ana@example.com")
        cls.teacher_record.user = cls.teacher_user
        cls.teacher_record.save()
        cls.subject.teachers.add(cls.teacher_record)

        cls.student_record = Student.objects.create(
            first_name="Ada",
            last_name="Lovelace",
            email="ada@example.com",
            course="Computing",
            date_of_birth="1815-12-10",
        )
        cls.student_user = make_user(Roles.STUDENT, "ada@example.com")
        cls.student_record.user = cls.student_user
        cls.student_record.save()

        cls.other_student = Student.objects.create(
            first_name="Grace",
            last_name="Hopper",
            email="grace@example.com",
            course="Computing",
            date_of_birth="1906-12-09",
        )


class LoginTests(BaseAcademicsMixin, TestCase):
    def test_anonymous_is_sent_to_login(self):
        response = self.client.get(reverse("student_list"))
        self.assertRedirects(
            response, f"{reverse('login')}?next={reverse('student_list')}"
        )

    def test_login_page_has_signup_link_without_subject_registration_link(self):
        response = self.client.get(reverse("login"))
        self.assertContains(response, reverse("signup"))
        self.assertContains(response, 'type="password"')
        self.assertContains(response, "form-control")
        self.assertContains(response, 'aria-label="Show password"')
        self.assertContains(response, "data-password-toggle")
        self.assertNotContains(response, "Already a student?")
        self.assertContains(response, 'aria-current="page"')

    def test_login_lands_on_dashboard(self):
        response = self.client.post(
            reverse("login"),
            {"username": "ada@example.com", "password": PASSWORD},
        )
        self.assertRedirects(response, reverse("dashboard"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.student_user.pk)

    def test_login_preserves_registration_redirect(self):
        registration_url = reverse("enroll_subjects")
        response = self.client.get(reverse("login"), {"next": registration_url})
        self.assertContains(response, f'value="{registration_url}"')

        response = self.client.post(
            reverse("login"),
            {
                "username": "ada@example.com",
                "password": PASSWORD,
                "next": registration_url,
            },
        )
        self.assertRedirects(response, registration_url)

    def test_wrong_password_stays_on_login(self):
        response = self.client.post(
            reverse("login"),
            {"username": "ada@example.com", "password": "wrong"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["user"].is_authenticated)

    def test_logout_signs_out(self):
        self.client.login(username="ada@example.com", password=PASSWORD)
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("login"))

    def test_dashboard_is_role_aware(self):
        self.client.login(username="ada@example.com", password=PASSWORD)
        response = self.client.get(reverse("dashboard"))
        self.assertTemplateUsed(response, "accounts/dashboard_student.html")
        self.assertContains(response, f"Student ID: {self.student_record.pk}")

        self.client.login(username="ana@example.com", password=PASSWORD)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/dashboard_teacher.html")

        self.client.login(username="admin@example.com", password=PASSWORD)
        response = self.client.get(reverse("dashboard"))
        self.assertTemplateUsed(response, "accounts/dashboard_admin.html")


class SignupTests(BaseAcademicsMixin, TestCase):
    def test_student_signup_course_is_a_program_dropdown(self):
        form = StudentSignUpForm()

        self.assertIsInstance(form.fields["course"].widget, forms.Select)
        self.assertIn(("Computing", "Computing"), list(form.fields["course"].choices))

    def test_signup_page_renders_crispy_form_fields(self):
        response = self.client.get(reverse("signup"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "form-control")
        self.assertContains(response, 'class="mb-3"')

    def test_student_signup_creates_profile_and_logs_user_in(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "new.student@example.com",
                "first_name": "New",
                "last_name": "Student",
                "course": "Computing",
                "date_of_birth": "2004-04-12",
                "password1": "Strong-test-password-2026",
                "password2": "Strong-test-password-2026",
                "role": Roles.ADMIN,
            },
        )

        self.assertRedirects(response, reverse("dashboard"))
        user = User.objects.get(username="new.student@example.com")
        student = Student.objects.get(user=user)
        self.assertEqual(user.role, Roles.STUDENT)
        self.assertEqual(student.email, user.email)
        self.assertEqual(student.course, "Computing")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_signup_rejects_an_existing_profile_email(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "ada@example.com",
                "first_name": "Duplicate",
                "last_name": "Student",
                "course": "Computing",
                "date_of_birth": "2004-04-12",
                "password1": "Strong-test-password-2026",
                "password2": "Strong-test-password-2026",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Student.objects.filter(email="ada@example.com").count(), 1)


class StudentCourseFormTests(BaseAcademicsMixin, TestCase):
    def test_add_student_course_is_a_program_dropdown(self):
        form = StudentForm()

        self.assertIsInstance(form.fields["course"].widget, forms.Select)
        self.assertIn(("Computing", "Computing"), list(form.fields["course"].choices))

    def test_edit_student_preserves_a_course_not_in_program_list(self):
        student = Student.objects.create(
            first_name="Legacy",
            last_name="Student",
            email="legacy@example.com",
            course="Old Course",
            date_of_birth="2000-01-01",
        )

        form = StudentForm(instance=student)

        self.assertIn(("Old Course", "Old Course"), list(form.fields["course"].choices))


class RoleAccessTests(BaseAcademicsMixin, TestCase):
    def test_student_cannot_open_admin_pages(self):
        for url in [
            reverse("student_list"),
            reverse("teacher_list"),
            reverse("enrollment_list"),
            reverse("program_create"),
            reverse("program_update", args=[self.program.pk]),
            reverse("subject_create"),
            reverse("subject_delete", args=[self.subject.pk]),
        ]:
            with self.subTest(url=url):
                self.client.login(username="ada@example.com", password=PASSWORD)
                self.assertEqual(self.client.get(url).status_code, 403)

    def test_student_can_browse_catalogue(self):
        self.client.login(username="ada@example.com", password=PASSWORD)
        self.assertEqual(self.client.get(reverse("program_list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("subject_list")).status_code, 200)

    def test_teacher_manages_programs_and_subjects(self):
        self.client.login(username="ana@example.com", password=PASSWORD)

        response = self.client.post(
            reverse("program_create"),
            {"name": "Physics", "code": "BSPHY", "description": "", "duration_years": 4},
        )
        self.assertRedirects(response, reverse("program_list"))
        self.assertTrue(Program.objects.filter(code="BSPHY").exists())

        response = self.client.post(
            reverse("subject_create"),
            {"name": "Quantum", "code": "PHY201", "program": self.program.pk},
        )
        self.assertRedirects(response, reverse("subject_list"))
        self.assertTrue(Subject.objects.filter(code="PHY201").exists())

    def test_teacher_cannot_manage_people(self):
        self.client.login(username="ana@example.com", password=PASSWORD)
        for url in [reverse("student_list"), reverse("teacher_list")]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)

    def test_admin_manages_everything(self):
        self.client.login(username="admin@example.com", password=PASSWORD)
        for url in [
            reverse("student_list"),
            reverse("teacher_list"),
            reverse("program_list"),
            reverse("subject_list"),
            reverse("enrollment_list"),
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)


class BulkEnrollmentTests(BaseAcademicsMixin, TestCase):
    def setUp(self):
        self.client.login(username="ada@example.com", password=PASSWORD)

    def test_enroll_page_lists_subjects_by_program(self):
        response = self.client.get(reverse("enroll_subjects"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "students/enroll_subjects.html")
        codes = [g["program"].code for g in response.context["groups"]]
        self.assertIn("COMP", codes)
        self.assertIn("NURS", codes)

    def test_student_enrolls_in_many_subjects_at_once(self):
        response = self.client.post(
            reverse("enroll_subjects"),
            {"subjects": [self.subject.pk, self.subject_2.pk, self.nursing_subject.pk]},
        )
        self.assertRedirects(response, reverse("my_subjects"))
        self.assertEqual(
            Enrollment.objects.filter(student=self.student_record).count(), 3
        )

    def test_already_enrolled_subject_rejects_the_whole_submission(self):
        Enrollment.objects.create(student=self.student_record, subject=self.subject)
        response = self.client.post(
            reverse("enroll_subjects"),
            {"subjects": [self.subject.pk, self.subject_2.pk]},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Enrollment.objects.filter(student=self.student_record).count(), 1)

    def test_enrolled_subject_is_not_listed_as_available(self):
        Enrollment.objects.create(student=self.student_record, subject=self.subject)
        response = self.client.get(reverse("enroll_subjects"))
        available_subjects = [
            subject
            for group in response.context["groups"]
            for subject in group["subjects"]
        ]
        self.assertNotIn(self.subject, available_subjects)
        self.assertIn(self.subject_2, available_subjects)

    def test_empty_selection_is_rejected(self):
        response = self.client.post(reverse("enroll_subjects"), {"subjects": []})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Enrollment.objects.filter(student=self.student_record).count(), 0)

    def test_my_subjects_only_shows_own_enrollments(self):
        Enrollment.objects.create(student=self.other_student, subject=self.subject)
        Enrollment.objects.create(student=self.student_record, subject=self.subject_2)

        response = self.client.get(reverse("my_subjects"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f"Student ID: {self.student_record.pk}")
        self.assertContains(
            response,
            f'href="{reverse("my_subjects")}" aria-current="page"',
        )
        enrollments = list(response.context["enrollments"])
        self.assertEqual(len(enrollments), 1)
        self.assertEqual(enrollments[0].subject, self.subject_2)

    def test_student_can_drop_own_subject(self):
        enrollment = Enrollment.objects.create(
            student=self.student_record, subject=self.subject
        )
        response = self.client.post(reverse("my_enrollment_delete", args=[enrollment.pk]))
        self.assertRedirects(response, reverse("my_subjects"))
        self.assertFalse(Enrollment.objects.filter(pk=enrollment.pk).exists())

    def test_student_cannot_drop_someone_elses_subject(self):
        enrollment = Enrollment.objects.create(
            student=self.other_student, subject=self.subject
        )
        response = self.client.post(reverse("my_enrollment_delete", args=[enrollment.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Enrollment.objects.filter(pk=enrollment.pk).exists())

    def test_student_edits_only_their_own_registration(self):
        Enrollment.objects.create(student=self.student_record, subject=self.subject)
        other_enrollment = Enrollment.objects.create(
            student=self.other_student, subject=self.subject_2
        )

        response = self.client.post(
            reverse("my_registration_edit"),
            {"subjects": [self.subject_2.pk, self.nursing_subject.pk]},
        )

        self.assertRedirects(response, reverse("my_subjects"))
        self.assertSetEqual(
            set(
                Enrollment.objects.filter(student=self.student_record).values_list(
                    "subject_id", flat=True
                )
            ),
            {self.subject_2.pk, self.nursing_subject.pk},
        )
        self.assertTrue(Enrollment.objects.filter(pk=other_enrollment.pk).exists())

    def test_student_cannot_save_an_empty_registration(self):
        enrollment = Enrollment.objects.create(
            student=self.student_record, subject=self.subject
        )
        response = self.client.post(reverse("my_registration_edit"), {"subjects": []})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Enrollment.objects.filter(pk=enrollment.pk).exists())

    def test_student_can_unenroll_from_all_their_subjects(self):
        Enrollment.objects.create(student=self.student_record, subject=self.subject)
        Enrollment.objects.create(student=self.student_record, subject=self.subject_2)
        other_enrollment = Enrollment.objects.create(
            student=self.other_student, subject=self.nursing_subject
        )

        confirmation = self.client.get(reverse("my_registration_unenroll"))
        self.assertEqual(confirmation.status_code, 200)
        self.assertEqual(
            Enrollment.objects.filter(student=self.student_record).count(), 2
        )

        response = self.client.post(reverse("my_registration_unenroll"))
        self.assertRedirects(response, reverse("my_subjects"))
        self.assertFalse(Enrollment.objects.filter(student=self.student_record).exists())
        self.assertTrue(Enrollment.objects.filter(pk=other_enrollment.pk).exists())


class AdminEnrollmentTests(BaseAcademicsMixin, TestCase):
    def setUp(self):
        self.client.login(username="admin@example.com", password=PASSWORD)

    def test_enrollment_table_lists_each_enrolled_student_once(self):
        Enrollment.objects.create(student=self.student_record, subject=self.subject)
        Enrollment.objects.create(student=self.student_record, subject=self.subject_2)
        Enrollment.objects.create(
            student=self.other_student, subject=self.nursing_subject
        )

        response = self.client.get(reverse("enrollment_list"))

        students = list(response.context["enrolled_students"])
        self.assertEqual(len(students), 2)
        student = next(s for s in students if s.pk == self.student_record.pk)
        self.assertEqual(student.subject_count, 2)
        self.assertContains(response, "<th>Student ID</th>")
        self.assertContains(response, f">{self.student_record.pk}</td>")
        self.assertContains(response, f"ID {self.student_record.pk} — Ada Lovelace")

    def test_student_directory_displays_student_ids(self):
        response = self.client.get(reverse("student_list"))
        self.assertContains(response, "<th>Student ID</th>")
        self.assertContains(response, f">{self.student_record.pk}</td>")
        self.assertContains(
            response,
            f'href="{reverse("student_list")}" aria-current="page"',
        )

    def test_admin_enrolls_student_in_multiple_subjects(self):
        response = self.client.post(
            reverse("enrollment_list"),
            {
                "student": self.student_record.pk,
                "subjects": [self.subject.pk, self.subject_2.pk],
            },
        )
        self.assertRedirects(
            response,
            f"{reverse('enrollment_list')}?student={self.student_record.pk}",
        )
        self.assertEqual(
            Enrollment.objects.filter(student=self.student_record).count(), 2
        )

    def test_already_enrolled_subject_rejects_admin_submission(self):
        Enrollment.objects.create(student=self.student_record, subject=self.subject)
        response = self.client.post(
            reverse("enrollment_list"),
            {
                "student": self.student_record.pk,
                "subjects": [self.subject.pk, self.subject_2.pk],
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Enrollment.objects.count(), 1)

    def test_admin_only_sees_subjects_not_already_taken_by_selected_student(self):
        Enrollment.objects.create(student=self.student_record, subject=self.subject)
        response = self.client.get(
            reverse("enrollment_list"),
            {"student": self.student_record.pk},
        )
        available_subjects = [
            subject
            for group in response.context["groups"]
            for subject in group["subjects"]
        ]
        self.assertNotIn(self.subject, available_subjects)
        self.assertIn(self.subject_2, available_subjects)

    def test_admin_views_students_subjects(self):
        Enrollment.objects.create(student=self.student_record, subject=self.subject)
        response = self.client.get(
            reverse("enrollment_student_detail", args=[self.student_record.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "students/enrollment_student_detail.html")
        self.assertContains(response, f"Student ID: {self.student_record.pk}")
        self.assertEqual(
            list(response.context["enrollments"]),
            [
                Enrollment.objects.get(
                    student=self.student_record,
                    subject=self.subject,
                )
            ],
        )

    def test_admin_edits_students_subjects(self):
        Enrollment.objects.create(student=self.student_record, subject=self.subject)
        response = self.client.post(
            reverse("enrollment_student_edit", args=[self.student_record.pk]),
            {"subjects": [self.subject_2.pk, self.nursing_subject.pk]},
        )
        self.assertRedirects(
            response,
            reverse("enrollment_student_detail", args=[self.student_record.pk]),
        )
        self.assertSetEqual(
            set(
                Enrollment.objects.filter(student=self.student_record).values_list(
                    "subject_id", flat=True
                )
            ),
            {self.subject_2.pk, self.nursing_subject.pk},
        )

    def test_edit_cannot_clear_every_subject(self):
        enrollment = Enrollment.objects.create(
            student=self.student_record, subject=self.subject
        )
        response = self.client.post(
            reverse("enrollment_student_edit", args=[self.student_record.pk]),
            {"subjects": []},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Enrollment.objects.filter(pk=enrollment.pk).exists())

    def test_admin_unenrolls_student_from_all_subjects(self):
        Enrollment.objects.create(student=self.student_record, subject=self.subject)
        Enrollment.objects.create(student=self.student_record, subject=self.subject_2)
        other_enrollment = Enrollment.objects.create(
            student=self.other_student, subject=self.nursing_subject
        )

        confirmation = self.client.get(
            reverse("enrollment_student_unenroll", args=[self.student_record.pk])
        )
        self.assertEqual(confirmation.status_code, 200)
        self.assertEqual(
            Enrollment.objects.filter(student=self.student_record).count(), 2
        )

        response = self.client.post(
            reverse("enrollment_student_unenroll", args=[self.student_record.pk])
        )
        self.assertRedirects(response, reverse("enrollment_list"))
        self.assertFalse(Enrollment.objects.filter(student=self.student_record).exists())
        self.assertTrue(Enrollment.objects.filter(pk=other_enrollment.pk).exists())

    def test_admin_unenrolls_student(self):
        enrollment = Enrollment.objects.create(
            student=self.student_record, subject=self.subject
        )
        response = self.client.post(reverse("enrollment_delete", args=[enrollment.pk]))
        self.assertRedirects(response, reverse("enrollment_list"))
        self.assertFalse(Enrollment.objects.filter(pk=enrollment.pk).exists())


class AccountLinkingTests(BaseAcademicsMixin, TestCase):
    def setUp(self):
        self.client.login(username="admin@example.com", password=PASSWORD)

    def test_new_student_gets_a_login(self):
        response = self.client.post(
            reverse("student_create"),
            {
                "first_name": "Alan",
                "last_name": "Turing",
                "email": "alan@example.com",
                "course": "Computing",
                "date_of_birth": "1912-06-23",
            },
        )
        self.assertRedirects(response, reverse("student_list"))

        student = Student.objects.get(email="alan@example.com")
        self.assertIsNotNone(student.user)
        self.assertEqual(student.user.role, Roles.STUDENT)
        self.assertTrue(student.user.check_password("changeme123"))

    def test_new_teacher_gets_a_login(self):
        response = self.client.post(
            reverse("teacher_create"),
            {
                "first_name": "Katherine",
                "last_name": "Johnson",
                "email": "katherine@example.com",
                "department": "Mathematics",
            },
        )
        self.assertRedirects(response, reverse("teacher_list"))

        teacher = Teacher.objects.get(email="katherine@example.com")
        self.assertIsNotNone(teacher.user)
        self.assertEqual(teacher.user.role, Roles.TEACHER)

    def test_password_change(self):
        self.client.logout()
        self.client.login(username="ada@example.com", password=PASSWORD)
        response = self.client.post(
            reverse("password_change"),
            {
                "old_password": PASSWORD,
                "new_password1": "Brand-New-Pass1",
                "new_password2": "Brand-New-Pass1",
            },
        )
        self.assertRedirects(response, reverse("dashboard"))
        self.student_user.refresh_from_db()
        self.assertTrue(self.student_user.check_password("Brand-New-Pass1"))


class DetailViewTests(BaseAcademicsMixin, TestCase):
    def setUp(self):
        self.client.login(username="admin@example.com", password=PASSWORD)

    def test_student_detail_shows_profile_and_enrollments(self):
        Enrollment.objects.create(student=self.student_record, subject=self.subject)
        response = self.client.get(
            reverse("student_detail", args=[self.student_record.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "students/student_detail.html")
        self.assertContains(response, self.student_record.email)
        self.assertContains(response, self.student_record.course)
        self.assertContains(response, self.subject.code)
        self.assertContains(
            response,
            f'href="{reverse("student_list")}" aria-current="page"',
        )

    def test_student_detail_lists_view_link_on_student_directory(self):
        response = self.client.get(reverse("student_list"))
        self.assertContains(
            response, reverse("student_detail", args=[self.student_record.pk])
        )

    def test_teacher_detail_shows_profile_and_subjects(self):
        response = self.client.get(
            reverse("teacher_detail", args=[self.teacher_record.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "teachers/teacher_detail.html")
        self.assertContains(response, self.teacher_record.email)
        self.assertContains(response, self.teacher_record.department)
        self.assertContains(response, self.subject.code)

    def test_teacher_detail_lists_view_link_on_teacher_directory(self):
        response = self.client.get(reverse("teacher_list"))
        self.assertContains(
            response, reverse("teacher_detail", args=[self.teacher_record.pk])
        )

    def test_program_detail_shows_subjects(self):
        response = self.client.get(reverse("program_detail", args=[self.program.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "students/program_detail.html")
        self.assertContains(response, self.program.code)
        self.assertContains(response, self.subject.code)

    def test_subject_detail_shows_teachers_and_enrolled_students(self):
        Enrollment.objects.create(student=self.student_record, subject=self.subject)
        response = self.client.get(reverse("subject_detail", args=[self.subject.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "students/subject_detail.html")
        self.assertContains(response, self.subject.code)
        self.assertContains(response, self.teacher_record.email)
        self.assertContains(response, self.student_record.email)

    def test_student_can_view_program_and_subject_details(self):
        self.client.login(username="ada@example.com", password=PASSWORD)
        for url in [
            reverse("program_detail", args=[self.program.pk]),
            reverse("subject_detail", args=[self.subject.pk]),
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_student_cannot_open_student_or_teacher_details(self):
        self.client.login(username="ada@example.com", password=PASSWORD)
        for url in [
            reverse("student_detail", args=[self.student_record.pk]),
            reverse("teacher_detail", args=[self.teacher_record.pk]),
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)

    def test_teacher_cannot_open_student_or_teacher_details(self):
        self.client.login(username="ana@example.com", password=PASSWORD)
        for url in [
            reverse("student_detail", args=[self.student_record.pk]),
            reverse("teacher_detail", args=[self.teacher_record.pk]),
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)
