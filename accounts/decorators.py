from functools import wraps

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Roles


def role_required(*roles):
    """Allow only authenticated users whose ``role`` is in ``roles``."""

    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if request.user.role in roles:
                return view_func(request, *args, **kwargs)
            return render(
                request,
                "403.html",
                {
                    "title": "Access denied",
                    "message": "Your account does not have permission to view this page.",
                },
                status=403,
            )

        return wrapper

    return decorator


admin_required = role_required(Roles.ADMIN)
staff_required = role_required(Roles.ADMIN, Roles.TEACHER)
student_required = role_required(Roles.STUDENT)
