import os
import secrets

from django.contrib.auth import get_user_model
from django.db import IntegrityError


def default_password():
    return os.getenv("DEFAULT_ACCOUNT_PASSWORD", "changeme123")


def _unique_username(base):
    User = get_user_model()
    if not User.objects.filter(username=base).exists():
        return base
    while True:
        candidate = f"{base}#{secrets.token_hex(2)}"
        if not User.objects.filter(username=candidate).exists():
            return candidate


def ensure_account(
    email,
    role,
    first_name="",
    last_name="",
    password=None,
    link=None,
    previous_email=None,
):
    """Create (or reuse) a login account for a Student/Teacher record.

    Returns ``(user, created)``. When ``link`` is given the account is attached
    to that Student/Teacher profile. Existing passwords are never overwritten.
    """
    User = get_user_model()
    password = password or default_password()
    created = False

    user = None
    if link is not None and link.user_id:
        user = link.user
    if user is None and email:
        user = User.objects.filter(username=email).first()

    if user is None:
        user = User(
            username=_unique_username(email),
            email=email,
            role=role,
            first_name=first_name,
            last_name=last_name,
        )
        user.set_password(password)
        user.save()
        created = True
    else:
        changed = False
        if email and user.email != email:
            user.email = email
            changed = True
        if (
            previous_email
            and user.username == previous_email
            and email
            and user.username != email
            and not User.objects.filter(username=email).exclude(pk=user.pk).exists()
        ):
            user.username = email
            changed = True
        if role and user.role != role:
            user.role = role
            changed = True
        if changed:
            user.save()

    if link is not None and link.user_id != user.pk:
        link.user = user
        link.save(update_fields=["user"])

    return user, created


def sync_profile_account(record, role, previous_email=None):
    try:
        return ensure_account(
            email=record.email,
            role=role,
            first_name=record.first_name,
            last_name=record.last_name,
            link=record,
            previous_email=previous_email,
        )
    except IntegrityError:
        return None, False


def created_account_message(user):
    return (
        f"Login created — username: {user.username}, "
        f"password: {default_password()}. Share it with the user so they can change it."
    )
