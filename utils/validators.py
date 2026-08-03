"""
AgriSense - Input Validators
Implements FR1 (Validate Registration Input), FR6 (Validate Login Credentials),
FR12 (Validate Profile Update Input), FR37 (Validate Feedback Input).
"""

import re

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_valid_email(email: str) -> bool:
    return bool(email) and bool(EMAIL_REGEX.match(email.strip()))


def is_strong_password(password: str) -> bool:
    """Password must be at least 8 characters with uppercase, lowercase, and numbers."""
    if not password or len(password) < 8:
        return False
    checks = [
        re.search(r"[A-Z]", password),
        re.search(r"[a-z]", password),
        re.search(r"[0-9]", password),
    ]
    return all(checks)


def validate_registration(*args, **kwargs):
    """
    Validates user-provided registration data for completeness and format correctness.
    Supports either (first_name, last_name, email, user_type, district, password, confirm_password)
    or (name, email, user_type, district, password, confirm_password) or keyword args.

    Returns (is_valid: bool, errors: list[str])
    """
    errors = []

    # Parse parameters flexibly
    name = kwargs.get("name")
    first_name = kwargs.get("first_name")
    last_name = kwargs.get("last_name")
    email = kwargs.get("email")
    user_type = kwargs.get("user_type")
    district = kwargs.get("district")
    password = kwargs.get("password")
    confirm_password = kwargs.get("confirm_password")

    if args:
        if len(args) == 7:
            first_name, last_name, email, user_type, district, password, confirm_password = args
        elif len(args) == 6:
            name, email, user_type, district, password, confirm_password = args

    # 1. Mandatory Name check
    if name is not None:
        if not str(name).strip():
            errors.append("Name is required.")
    else:
        if not first_name or not str(first_name).strip():
            errors.append("First name is required.")
        if not last_name or not str(last_name).strip():
            errors.append("Last name is required.")

    # 2. Email format & empty check
    if not email or not str(email).strip():
        errors.append("Email is required.")
    elif not is_valid_email(email):
        errors.append("Email must follow standard format.")

    # 3. User Type check
    if not user_type or not str(user_type).strip():
        errors.append("User type is required.")
    elif user_type not in ("Farmer", "Trader", "Policymaker"):
        errors.append("User type must be Farmer, Trader, or Policymaker.")

    # 4. District/Region check
    if not district or not str(district).strip():
        errors.append("District/Region is required.")

    # 5. Password strength check
    if not password:
        errors.append("Password is required.")
    elif not is_strong_password(password):
        errors.append("Password must be at least 8 characters with uppercase, lowercase, and numbers.")

    # 6. Confirm Password check
    if not confirm_password:
        errors.append("Confirm Password is required.")
    elif password != confirm_password:
        errors.append("Passwords do not match.")

    return (len(errors) == 0, errors)


def validate_login(email, password):
    errors = []
    if not is_valid_email(email):
        errors.append("Enter a valid email address.")
    if not password:
        errors.append("Password is required.")
    return (len(errors) == 0, errors)


def validate_feedback(message: str) -> tuple:
    errors = []
    if not message or not message.strip():
        errors.append("Feedback cannot be empty.")
    elif len(message.strip()) < 10:
        errors.append("Feedback must be at least 10 characters.")
    elif len(message.strip()) > 1000:
        errors.append("Feedback must not exceed 1000 characters.")
    return (len(errors) == 0, errors)
