from django.contrib.auth.decorators import user_passes_test
from .models import User

def is_staff_role(user):
    return user.is_authenticated and (user.is_superuser or user.role in [User.Role.ADMIN, User.Role.DOCTOR, User.Role.RECEPTIONIST])

def staff_required(view_func):
    return user_passes_test(is_staff_role, login_url="login")(view_func)

def doctor_required(view_func):
    return user_passes_test(lambda u: u.is_authenticated and (u.is_superuser or u.role in [User.Role.DOCTOR, User.Role.ADMIN]), login_url="login")(view_func)
