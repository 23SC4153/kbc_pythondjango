from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from students.models import Enrollment, Program, Student, Subject
from teachers.models import Teacher

from .forms import LoginForm, PasswordUpdateForm, StudentSignUpForm
from .models import Roles


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        messages.success(request, f"Welcome back, {request.user.display_name}.")
        target = request.POST.get("next") or request.GET.get("next", "")
        if target and url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}):
            return redirect(target)
        return redirect("dashboard")

    return render(
        request,
        "accounts/login.html",
        {
            "form": form,
            "next_url": request.POST.get("next") or request.GET.get("next", ""),
        },
    )


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = StudentSignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            user = form.save()
        except IntegrityError:
            form.add_error("username", "An account already exists for this email.")
        else:
            login(request, user)
            messages.success(request, "Your student account has been created.")
            return redirect("dashboard")

    return render(request, "accounts/signup.html", {"form": form})


@require_POST
def logout_view(request):
    if request.user.is_authenticated:
        logout(request)
        messages.success(request, "You have been signed out.")
    return redirect("login")


@login_required
def password_change_view(request):
    form = PasswordUpdateForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        messages.success(request, "Password updated successfully.")
        return redirect("dashboard")
    return render(request, "accounts/password_change.html", {"form": form})


@login_required
def dashboard(request):
    user = request.user
    context = {"role": user.role}

    if user.role == Roles.ADMIN:
        context.update(
            {
                "student_count": Student.objects.count(),
                "teacher_count": Teacher.objects.count(),
                "program_count": Program.objects.count(),
                "subject_count": Subject.objects.count(),
                "enrollment_count": Enrollment.objects.count(),
            }
        )
        template = "accounts/dashboard_admin.html"
    elif user.role == Roles.TEACHER:
        teacher = getattr(user, "teacher_profile", None)
        subjects = (
            Subject.objects.select_related("program")
            .filter(teachers=teacher)
            .distinct()
            if teacher
            else Subject.objects.none()
        )
        context.update(
            {
                "teacher": teacher,
                "subjects": subjects,
                "program_count": Program.objects.count(),
            }
        )
        template = "accounts/dashboard_teacher.html"
    else:
        student = getattr(user, "student_profile", None)
        enrollments = (
            Enrollment.objects.select_related("subject", "subject__program")
            .filter(student=student)
            if student
            else Enrollment.objects.none()
        )
        context.update(
            {
                "student": student,
                "enrollments": enrollments,
                "enrolled_count": enrollments.count(),
                "subject_count": Subject.objects.count(),
            }
        )
        template = "accounts/dashboard_student.html"

    return render(request, template, context)
