from datetime import date, datetime

from django.utils import timezone
from rest_framework.exceptions import ValidationError


def validate_age(request):
    auth = getattr(request, "auth", None)

    if auth is not None:
        birthdate = auth.get("birthdate") if hasattr(auth, "get") else None
        if birthdate is None and hasattr(auth, "payload"):
            birthdate = auth.payload.get("birthdate")
    else:
        birthdate = getattr(getattr(request, "user", None), "birthdate", None)

    if not birthdate:
        raise ValidationError("Укажите дату рождения, чтобы создать продукт.")

    if isinstance(birthdate, datetime):
        birthdate = birthdate.date()
    elif isinstance(birthdate, str):
        try:
            birthdate = date.fromisoformat(birthdate)
        except ValueError:
            raise ValidationError("Укажите дату рождения, чтобы создать продукт.")

    today = timezone.localdate()
    age = today.year - birthdate.year - ((today.month, today.day) < (birthdate.month, birthdate.day))

    if age < 18:
        raise ValidationError("Вам должно быть 18 лет, чтобы создать продукт.")

    return birthdate
