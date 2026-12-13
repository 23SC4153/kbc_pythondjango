from django.contrib import messages
from django.db import IntegrityError, models
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import admin_required
from accounts.models import Roles
from accounts.services import created_account_message, sync_profile_account

from .forms import TeacherForm
from .models import Teacher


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
    return render(request, "teachers/teacher_list.html", {"teachers": teachers, "query": query})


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
        "teachers/teacher_detail.html",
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
            user, created = sync_profile_account(teacher, Roles.TEACHER)
            messages.success(
                request,
                created_account_message(user) if created else "Teacher added successfully.",
            )
            return redirect("teacher_list")
    return render(request, "teachers/teacher_form.html", {"form": form, "title": "Add teacher"})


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
            sync_profile_account(teacher, Roles.TEACHER, previous_email=previous_email)
            messages.success(request, "Teacher updated successfully.")
            return redirect("teacher_list")
    return render(request, "teachers/teacher_form.html", {"form": form, "title": "Edit teacher"})


@admin_required
def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == "POST":
        teacher.delete()
        messages.success(request, "Teacher deleted successfully.")
        return redirect("teacher_list")
    return render(request, "teachers/teacher_confirm_delete.html", {"teacher": teacher})
