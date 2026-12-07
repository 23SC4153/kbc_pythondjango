from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, models, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from accounts.decorators import admin_required, staff_required, student_required
from accounts.models import Roles
from accounts.services import default_password, ensure_account

from .forms import (
    BulkEnrollmentForm,
    EnrollmentEditForm,
    EnrollmentStudentForm,
    ProgramForm,
    StudentForm,
    SubjectForm,
    TeacherForm,
)
from .models import Enrollment, Program, Student, Subject, Teacher


def welcome(request):
    return render(request, "welcome.html")


def about(request):
    return render(request, "about.html")


def _sync_account(record, role, previous_email=None):
    try:
        user, created = ensure_account(
            email=record.email,
            role=role,
            first_name=record.first_name,
            last_name=record.last_name,
            link=record,
            previous_email=previous_email,
        )
    except IntegrityError:
        return None, False
    return user, created


def _created_account_message(user):
    return (
        f"Login created — username: {user.username}, "
        f"password: {default_password()}. Share it with the user so they can change it."
    )


def _student_profile(request):
    student = getattr(request.user, "student_profile", None)
    if student is None:
        messages.error(
            request,
            "Your account is not linked to a student record. Please contact the administrator.",
        )
        return None
    return student


# ---------------------------------------------------------------- students ---

@admin_required
def student_list(request):
    query = request.GET.get("q", "").strip()
    students = Student.objects.select_related("user")
    if query:
        students = students.filter(
            models.Q(first_name__icontains=query)
            | models.Q(last_name__icontains=query)
            | models.Q(email__icontains=query)
            | models.Q(course__icontains=query)
        )
    return render(request, "students/student_list.html", {"students": students, "query": query})


@admin_required
def student_detail(request, pk):
    student = get_object_or_404(Student.objects.select_related("user"), pk=pk)
    enrollments = (
        Enrollment.objects.filter(student=student)
        .select_related("subject", "subject__program")
        .prefetch_related("subject__teachers")
        .order_by("subject__program__name", "subject__name")
    )
    return render(
        request,
        "students/student_detail.html",
        {"student": student, "enrollments": enrollments},
    )


@admin_required
def student_create(request):
    form = StudentForm(request.POST or None)
    if form.is_valid():
        try:
            student = form.save()
        except IntegrityError:
            form.add_error("email", "A student with this email already exists.")
        else:
            user, created = _sync_account(student, Roles.STUDENT)
            messages.success(
                request,
                _created_account_message(user) if created else "Student added successfully.",
            )
            return redirect("student_list")
    return render(request, "students/student_form.html", {"form": form, "title": "Add student"})


@admin_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    previous_email = student.email
    form = StudentForm(request.POST or None, instance=student)
    if form.is_valid():
        try:
            student = form.save()
        except IntegrityError:
            form.add_error("email", "A student with this email already exists.")
        else:
            _sync_account(student, Roles.STUDENT, previous_email=previous_email)
            messages.success(request, "Student updated successfully.")
            return redirect("student_list")
    return render(request, "students/student_form.html", {"form": form, "title": "Edit student"})


@admin_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        student.delete()
        messages.success(request, "Student deleted successfully.")
        return redirect("student_list")
    return render(request, "students/student_confirm_delete.html", {"student": student})


# --------------------------------------------------------------- programs ---

@login_required
def program_list(request):
    query = request.GET.get("q", "").strip()
    programs = Program.objects.all()
    if query:
        programs = programs.filter(
            models.Q(name__icontains=query)
            | models.Q(code__icontains=query)
            | models.Q(description__icontains=query)
        )
    return render(request, "students/program_list.html", {"programs": programs, "query": query})


@login_required
def program_detail(request, pk):
    program = get_object_or_404(Program, pk=pk)
    subjects = (
        program.subjects.prefetch_related("teachers")
        .annotate(student_count=models.Count("enrollments"))
        .order_by("name")
    )
    return render(
        request,
        "students/program_detail.html",
        {"program": program, "subjects": subjects},
    )


@staff_required
def program_create(request):
    form = ProgramForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Program added successfully.")
        return redirect("program_list")
    return render(request, "students/program_form.html", {"form": form, "title": "Add program"})


@staff_required
def program_update(request, pk):
    program = get_object_or_404(Program, pk=pk)
    form = ProgramForm(request.POST or None, instance=program)
    if form.is_valid():
        form.save()
        messages.success(request, "Program updated successfully.")
        return redirect("program_list")
    return render(request, "students/program_form.html", {"form": form, "title": "Edit program"})


@staff_required
def program_delete(request, pk):
    program = get_object_or_404(Program, pk=pk)
    if request.method == "POST":
        program.delete()
        messages.success(request, "Program deleted successfully.")
        return redirect("program_list")
    return render(request, "students/program_confirm_delete.html", {"program": program})


# --------------------------------------------------------------- teachers ---

@admin_required
def teacher_list(request):
    query = request.GET.get("q", "").strip()
    teachers = Teacher.objects.select_related("user")
    if query:
        teachers = teachers.filter(
            models.Q(first_name__icontains=query)
            | models.Q(last_name__icontains=query)
            | models.Q(email__icontains=query)
            | models.Q(department__icontains=query)
        )
    return render(request, "students/teacher_list.html", {"teachers": teachers, "query": query})


@admin_required
def teacher_detail(request, pk):
    teacher = get_object_or_404(Teacher.objects.prefetch_related("subjects__program"), pk=pk)
    subjects = (
        teacher.subjects.select_related("program")
        .annotate(student_count=models.Count("enrollments"))
        .order_by("program__name", "name")
    )
    return render(
        request,
        "students/teacher_detail.html",
        {"teacher": teacher, "subjects": subjects},
    )


@admin_required
def teacher_create(request):
    form = TeacherForm(request.POST or None)
    if form.is_valid():
        try:
            teacher = form.save()
        except IntegrityError:
            form.add_error("email", "A teacher with this email already exists.")
        else:
            user, created = _sync_account(teacher, Roles.TEACHER)
            messages.success(
                request,
                _created_account_message(user) if created else "Teacher added successfully.",
            )
            return redirect("teacher_list")
    return render(request, "students/teacher_form.html", {"form": form, "title": "Add teacher"})


@admin_required
def teacher_update(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    previous_email = teacher.email
    form = TeacherForm(request.POST or None, instance=teacher)
    if form.is_valid():
        try:
            teacher = form.save()
        except IntegrityError:
            form.add_error("email", "A teacher with this email already exists.")
        else:
            _sync_account(teacher, Roles.TEACHER, previous_email=previous_email)
            messages.success(request, "Teacher updated successfully.")
            return redirect("teacher_list")
    return render(request, "students/teacher_form.html", {"form": form, "title": "Edit teacher"})


@admin_required
def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == "POST":
        teacher.delete()
        messages.success(request, "Teacher deleted successfully.")
        return redirect("teacher_list")
    return render(request, "students/teacher_confirm_delete.html", {"teacher": teacher})


# --------------------------------------------------------------- subjects ---

@login_required
def subject_list(request):
    query = request.GET.get("q", "").strip()
    subjects = Subject.objects.select_related("program").prefetch_related("teachers")
    if query:
        subjects = subjects.filter(
            models.Q(name__icontains=query)
            | models.Q(code__icontains=query)
            | models.Q(program__name__icontains=query)
            | models.Q(program__code__icontains=query)
        )
    return render(request, "students/subject_list.html", {"subjects": subjects, "query": query})


@login_required
def subject_detail(request, pk):
    subject = get_object_or_404(
        Subject.objects.select_related("program").prefetch_related("teachers"), pk=pk
    )
    enrollments = (
        Enrollment.objects.filter(subject=subject)
        .select_related("student")
        .order_by("student__last_name", "student__first_name")
    )
    return render(
        request,
        "students/subject_detail.html",
        {"subject": subject, "enrollments": enrollments},
    )


@staff_required
def subject_create(request):
    form = SubjectForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Subject added successfully.")
        return redirect("subject_list")
    return render(request, "students/subject_form.html", {"form": form, "title": "Add subject"})


@staff_required
def subject_update(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    form = SubjectForm(request.POST or None, instance=subject)
    if form.is_valid():
        form.save()
        messages.success(request, "Subject updated successfully.")
        return redirect("subject_list")
    return render(request, "students/subject_form.html", {"form": form, "title": "Edit subject"})


@staff_required
def subject_delete(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == "POST":
        subject.delete()
        messages.success(request, "Subject deleted successfully.")
        return redirect("subject_list")
    return render(request, "students/subject_confirm_delete.html", {"subject": subject})


# ----------------------------------------------------------- enrollments ---

def _subject_groups(subjects):
    groups = {}
    for subject in subjects:
        group = groups.setdefault(
            subject.program_id,
            {"program": subject.program, "subjects": []},
        )
        group["subjects"].append(subject)
    return list(groups.values())


def _save_enrollment_selection(student, subjects):
    subject_ids = [subject.pk for subject in subjects]
    with transaction.atomic():
        Enrollment.objects.filter(student=student).exclude(
            subject_id__in=subject_ids
        ).delete()
        for subject in subjects:
            Enrollment.objects.get_or_create(student=student, subject=subject)


@admin_required
def enrollment_list(request):
    enrolled_students = (
        Student.objects.filter(enrollments__isnull=False)
        .annotate(subject_count=models.Count("enrollments"))
        .order_by("last_name", "first_name")
    )
    student_form = EnrollmentStudentForm(
        request.POST if request.method == "POST" else request.GET or None
    )
    selected_student = None
    if student_form.is_valid():
        selected_student = student_form.cleaned_data["student"]

    form = None
    groups = []
    if selected_student is not None:
        form = BulkEnrollmentForm(
            request.POST if request.method == "POST" else None,
            student=selected_student,
        )
        available = list(
            form.fields["subjects"]
            .queryset.select_related("program")
            .order_by("program__name", "name")
        )
        groups = _subject_groups(available)

        if request.method == "POST" and form.is_valid():
            created_count = 0
            with transaction.atomic():
                for subject in form.cleaned_data["subjects"]:
                    _, created = Enrollment.objects.get_or_create(
                        student=selected_student,
                        subject=subject,
                    )
                    created_count += created
            if created_count:
                messages.success(
                    request,
                    f"Enrolled student in {created_count} subject(s) successfully.",
                )
            else:
                messages.info(
                    request,
                    "Those subjects were already on the student's enrollment list.",
                )
            return redirect(f"{reverse('enrollment_list')}?student={selected_student.pk}")

    return render(
        request,
        "students/enrollment_list.html",
        {
            "enrolled_students": enrolled_students,
            "student_form": student_form,
            "selected_student": selected_student,
            "form": form,
            "groups": groups,
            "selected_ids": (
                set(request.POST.getlist("subjects"))
                if request.method == "POST"
                else set()
            ),
        },
    )


@admin_required
def enrollment_student_detail(request, student_pk):
    student = get_object_or_404(Student, pk=student_pk)
    enrollments = (
        Enrollment.objects.filter(student=student)
        .select_related("subject", "subject__program")
        .prefetch_related("subject__teachers")
    )
    return render(
        request,
        "students/enrollment_student_detail.html",
        {"student": student, "enrollments": enrollments},
    )


@admin_required
def enrollment_student_edit(request, student_pk):
    student = get_object_or_404(Student, pk=student_pk)
    current_subject_ids = list(
        Enrollment.objects.filter(student=student).values_list("subject_id", flat=True)
    )
    form = EnrollmentEditForm(
        request.POST if request.method == "POST" else None,
        initial={"subjects": current_subject_ids},
    )
    subjects = list(
        Subject.objects.select_related("program")
        .order_by("program__name", "name")
    )
    groups = _subject_groups(subjects)
    selected_ids = (
        set(request.POST.getlist("subjects"))
        if request.method == "POST"
        else {str(subject_id) for subject_id in current_subject_ids}
    )

    if request.method == "POST" and form.is_valid():
        selected_subjects = list(form.cleaned_data["subjects"])
        _save_enrollment_selection(student, selected_subjects)
        messages.success(request, f"Enrollments updated for {student}.")
        return redirect("enrollment_student_detail", student_pk=student.pk)

    return render(
        request,
        "students/enrollment_student_edit.html",
        {
            "student": student,
            "form": form,
            "groups": groups,
            "selected_ids": selected_ids,
        },
    )


@admin_required
def enrollment_student_unenroll(request, student_pk):
    student = get_object_or_404(Student, pk=student_pk)
    if request.method == "POST":
        deleted_count, _ = Enrollment.objects.filter(student=student).delete()
        messages.success(
            request,
            f"Unenrolled {student} from {deleted_count} subject(s).",
        )
        return redirect("enrollment_list")
    return render(
        request,
        "students/enrollment_student_confirm_unenroll.html",
        {"student": student},
    )


@admin_required
@require_POST
def enrollment_delete(request, pk):
    enrollment = get_object_or_404(Enrollment, pk=pk)
    enrollment.delete()
    messages.success(request, "Student unenrolled from subject.")
    return redirect("enrollment_list")


@student_required
def enroll_subjects(request):
    student = _student_profile(request)
    if student is None:
        return redirect("dashboard")

    enrolled_ids = set(
        Enrollment.objects.filter(student=student).values_list("subject_id", flat=True)
    )
    available = (
        Subject.objects.select_related("program")
        .exclude(pk__in=enrolled_ids)
        .order_by("program__name", "name")
    )
    available_ids = set(available.values_list("pk", flat=True))

    form = BulkEnrollmentForm(
        request.POST if request.method == "POST" else None,
        student=student,
    )

    if request.method == "POST" and form.is_valid():
        chosen = form.cleaned_data["subjects"]
        created_count = 0
        with transaction.atomic():
            for subject in chosen:
                _, created = Enrollment.objects.get_or_create(
                    student=student,
                    subject=subject,
                )
                created_count += created
        if created_count:
            messages.success(
                request,
                f"Enrolled in {created_count} subject(s) successfully.",
            )
        else:
            messages.info(request, "Those subjects were already on your list.")
        return redirect("my_subjects")

    groups = []
    for program in Program.objects.order_by("name").prefetch_related("subjects"):
        subjects = [s for s in program.subjects.all() if s.pk in available_ids]
        if subjects:
            groups.append({"program": program, "subjects": subjects})

    selected_ids = set(request.POST.getlist("subjects")) if request.method == "POST" else set()

    return render(
        request,
        "students/enroll_subjects.html",
        {
            "form": form,
            "groups": groups,
            "selected_ids": selected_ids,
            "student": student,
            "enrolled_count": len(enrolled_ids),
        },
    )


@student_required
def my_subjects(request):
    student = _student_profile(request)
    if student is None:
        return redirect("dashboard")

    enrollments = (
        Enrollment.objects.select_related("subject", "subject__program")
        .filter(student=student)
        .order_by("subject__program__name", "subject__name")
    )
    return render(
        request,
        "students/my_subjects.html",
        {"enrollments": enrollments, "student": student},
    )


@student_required
def my_registration_edit(request):
    student = _student_profile(request)
    if student is None:
        return redirect("dashboard")

    current_subject_ids = list(
        Enrollment.objects.filter(student=student).values_list("subject_id", flat=True)
    )
    form = EnrollmentEditForm(
        request.POST if request.method == "POST" else None,
        initial={"subjects": current_subject_ids},
    )
    subjects = list(
        Subject.objects.select_related("program")
        .order_by("program__name", "name")
    )
    selected_ids = (
        set(request.POST.getlist("subjects"))
        if request.method == "POST"
        else {str(subject_id) for subject_id in current_subject_ids}
    )

    if request.method == "POST" and form.is_valid():
        _save_enrollment_selection(student, list(form.cleaned_data["subjects"]))
        messages.success(request, "Your subject registration was updated.")
        return redirect("my_subjects")

    return render(
        request,
        "students/my_registration_edit.html",
        {
            "student": student,
            "form": form,
            "groups": _subject_groups(subjects),
            "selected_ids": selected_ids,
        },
    )


@student_required
def my_registration_unenroll(request):
    student = _student_profile(request)
    if student is None:
        return redirect("dashboard")

    if request.method == "POST":
        deleted_count, _ = Enrollment.objects.filter(student=student).delete()
        messages.success(
            request,
            f"You were unenrolled from {deleted_count} subject(s).",
        )
        return redirect("my_subjects")

    return render(
        request,
        "students/my_registration_confirm_unenroll.html",
        {"student": student},
    )


@student_required
@require_POST
def my_enrollment_delete(request, pk):
    student = _student_profile(request)
    if student is None:
        return redirect("dashboard")

    enrollment = get_object_or_404(Enrollment, pk=pk, student=student)
    enrollment.delete()
    messages.success(request, f"Dropped {enrollment.subject} from your subjects.")
    return redirect("my_subjects")
