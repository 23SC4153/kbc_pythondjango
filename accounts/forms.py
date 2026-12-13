from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, UserCreationForm
from django.db import transaction

from students.models import Program, Student
from teachers.models import Teacher

from .models import Roles, User


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Email or username",
        widget=forms.TextInput(
            attrs={
                "placeholder": "you@example.com",
                "autofocus": True,
                "autocomplete": "username",
            }
        ),
    )
    password = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Your password",
                "autocomplete": "current-password",
            }
        ),
    )


class PasswordUpdateForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("placeholder", field.label or "")


class StudentSignUpForm(UserCreationForm):
    username = forms.EmailField(
        label="School email",
        widget=forms.EmailInput(
            attrs={"placeholder": "you@example.com", "autocomplete": "email"}
        ),
    )
    first_name = forms.CharField(max_length=100)
    last_name = forms.CharField(max_length=100)
    course = forms.ChoiceField(
        choices=(),
        label="Course",
        help_text="Choose your course/program.",
    )
    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}),
    )

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["course"].choices = [("", "Select a course")] + [
            (name, name)
            for name in Program.objects.order_by("name").values_list("name", flat=True)
        ]

    def clean_username(self):
        email = self.cleaned_data.get("username")
        if not email:
            return email
        email = email.strip().lower()
        if (
            User.objects.filter(username__iexact=email).exists()
            or User.objects.filter(email__iexact=email).exists()
            or Student.objects.filter(email__iexact=email).exists()
            or Teacher.objects.filter(email__iexact=email).exists()
        ):
            raise forms.ValidationError("An account already exists for this email.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["username"]
        user.role = Roles.STUDENT
        if commit:
            with transaction.atomic():
                user.save()
                Student.objects.create(
                    user=user,
                    first_name=user.first_name,
                    last_name=user.last_name,
                    email=user.email,
                    course=self.cleaned_data["course"],
                    date_of_birth=self.cleaned_data["date_of_birth"],
                )
        return user
