from django import forms

from .models import Program, Student, Subject, Teacher


class StudentForm(forms.ModelForm):
    course = forms.ChoiceField(
        choices=(),
        label="Course",
        help_text="Choose a course/program.",
    )

    class Meta:
        model = Student
        fields = ["first_name", "last_name", "email", "course", "date_of_birth"]
        widgets = {
            "date_of_birth": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        program_names = list(Program.objects.order_by("name").values_list("name", flat=True))
        current_course = self.instance.course if self.instance.pk else ""
        if current_course and current_course not in program_names:
            program_names.insert(0, current_course)
        self.fields["course"].choices = [("", "Select a course")] + [
            (name, name) for name in program_names
        ]


class ProgramForm(forms.ModelForm):
    class Meta:
        model = Program
        fields = ["name", "code", "description", "duration_years"]


class TeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = ["first_name", "last_name", "email", "department"]


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ["name", "code", "program", "teachers"]


class EnrollmentStudentChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, student):
        return f"ID {student.pk} — {student}"


class EnrollmentStudentForm(forms.Form):
    student = EnrollmentStudentChoiceField(
        queryset=Student.objects.all(),
        label="Student",
    )


class BulkEnrollmentForm(forms.Form):
    """Lets a student register for multiple subjects in one submission."""

    subjects = forms.ModelMultipleChoiceField(
        queryset=Subject.objects.none(),
        required=False,
        error_messages={
            "invalid_choice": "One or more chosen subjects are no longer available.",
        },
    )

    def __init__(self, *args, student, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["subjects"].queryset = Subject.objects.exclude(
            enrollments__student=student
        )

    def clean_subjects(self):
        subjects = self.cleaned_data.get("subjects") or []
        if not subjects:
            raise forms.ValidationError("Select at least one subject to enroll in.")
        return subjects


class EnrollmentEditForm(forms.Form):
    subjects = forms.ModelMultipleChoiceField(
        queryset=Subject.objects.all(),
        required=False,
        error_messages={
            "invalid_choice": "One or more selected subjects are no longer available.",
        },
    )

    def clean_subjects(self):
        subjects = self.cleaned_data.get("subjects") or []
        if not subjects:
            raise forms.ValidationError(
                "Keep at least one subject. Use Unenroll to remove every subject."
            )
        return subjects
