import os
import re
from datetime import date, datetime


class ValidationError(Exception):
    """Raised with a message that is safe to show to the user."""


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif"}
MAX_IMAGE_MB = 15
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def require(value, field_name, max_length=None):
    value = (value or "").strip()
    if not value:
        raise ValidationError(f"{field_name} is required.")
    if max_length and len(value) > max_length:
        raise ValidationError(f"{field_name} must be at most {max_length} characters.")
    return value


def optional(value, field_name, max_length):
    value = (value or "").strip()
    if len(value) > max_length:
        raise ValidationError(f"{field_name} must be at most {max_length} characters.")
    return value


def parse_date(text, field_name="Date"):
    text = (text or "").strip()
    try:
        value = datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError(f"{field_name} must look like 2026-12-31 (YYYY-MM-DD).")
    if value > date.today():
        raise ValidationError(f"{field_name} cannot be in the future.")
    return value


def validate_email(email):
    email = (email or "").strip().lower()
    if not _EMAIL.match(email):
        raise ValidationError("Please enter a valid email address.")
    return email


def validate_image_path(path):
    if not path or not os.path.isfile(path):
        raise ValidationError("The selected photo could not be found.")
    if os.path.splitext(path)[1].lower() not in IMAGE_EXTENSIONS:
        raise ValidationError("Please choose a JPG, PNG or WEBP image.")
    if os.path.getsize(path) > MAX_IMAGE_MB * 1024 * 1024:
        raise ValidationError(f"The photo is larger than {MAX_IMAGE_MB} MB.")
    return path


def phone_digits(text):
    """Return an international-style digit string if the text holds a phone number."""
    digits = re.sub(r"[^\d+]", "", text or "")
    plain = digits.lstrip("+")
    if len(plain) < 10 or len(plain) > 15 or not plain.isdigit():
        return ""
    if plain.startswith("0") and len(plain) == 11:      # 03xx... -> 923xx...
        plain = "92" + plain[1:]
    return plain
