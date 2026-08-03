"""
AgriSense - Authentication Service
Implements:
  FR2   Check Email Uniqueness
  FR3   Create User Account
  FR4   Send Verification Email
  FR5   Activate User Account
  FR6   Validate Login Credentials
  FR7   Verify Account Activation Status
  FR9   Retrieve User Role
  FR10  Redirect to Role-Based Dashboard
"""

from datetime import datetime, timezone, timedelta
import logging
from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError

from config import MAX_FAILED_LOGIN_ATTEMPTS, LOCKOUT_DURATION_MINUTES
from database.db_manager import get_session
from database.models import User, UserProfile, VerificationToken
from utils.security import hash_password, verify_password, generate_verification_token, verify_verification_token
from utils.validators import validate_registration, validate_login

logger = logging.getLogger("agrisense.auth")
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("[%(asctime)s] %(levelname)s - %(name)s: %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
logger.setLevel(logging.INFO)


class AuthError(Exception):
    pass


def check_email_exists(email: str) -> bool:
    """
    FR2: Check Email Uniqueness.
    Verifies that the email address provided is not already registered in the system.
    Supports case-insensitive comparison across all user types and handles database query errors gracefully.

    :param email: Email address to verify.
    :return: True if email exists (already registered), False otherwise.
    :raises AuthError: If a database error occurs during query execution.
    """
    if not email or not str(email).strip():
        return False

    session = get_session()
    try:
        cleaned_email = str(email).strip().lower()
        existing = session.query(User).filter(
            func.lower(User.email) == cleaned_email
        ).first()
        return existing is not None
    except SQLAlchemyError as e:
        session.rollback()
        raise AuthError("Database query error occurred while checking email uniqueness.") from e
    finally:
        session.close()


def is_email_unique(email: str) -> bool:
    """
    Returns True if email is unique (not registered yet), False if already exists.
    """
    return not check_email_exists(email)


def create_user_account(first_name: str, last_name: str, email: str,
                        user_type: str, password_hash: str, status: str = "inactive",
                        preferred_crop: str = None) -> int:
    """
    FR3: Create User Account.
    Creates a new user account record in the database with default 'inactive' status,
    auto-generated unique user ID, and creation timestamp.

    :param first_name: First name of the user
    :param last_name: Last name of the user
    :param email: Validated, unique email address
    :param user_type: Farmer / Trader / Policymaker
    :param password_hash: Hashed password string (must be hashed before storage)
    :param status: Account status (defaults to 'inactive' per FR3 business rules)
    :param preferred_crop: Preferred crop selection (optional)
    :return: Auto-generated unique user_id (int)
    :raises AuthError: If a database error occurs during account creation.
    """
    session = get_session()
    try:
        user = User(
            first_name=first_name.strip(),
            last_name=last_name.strip(),
            email=email.strip().lower(),
            password_hash=password_hash,
            user_type=user_type,
            status=status,
        )
        session.add(user)
        session.flush()  # Auto-generates unique user_id and records created_at timestamp

        profile = UserProfile(
            user_id=user.user_id,
            preferred_crops=preferred_crop,
        )
        session.add(profile)

        session.commit()
        return user.user_id
    except SQLAlchemyError as e:
        session.rollback()
        raise AuthError("Database error occurred while creating user account.") from e
    finally:
        session.close()


def register_user(first_name, last_name, email, user_type, district,
                   password, confirm_password, preferred_crop=None, status="active"):
    is_valid, errors = validate_registration(
        first_name, last_name, email, user_type, district,
        password, confirm_password
    )
    if not is_valid:
        raise AuthError(" ".join(errors))

    if check_email_exists(email):
        raise AuthError("An account with this email already exists.")

    hashed_pw = hash_password(password)
    return create_user_account(
        first_name=first_name,
        last_name=last_name,
        email=email,
        user_type=user_type,
        password_hash=hashed_pw,
        status=status,
        preferred_crop=preferred_crop,
    )


def create_verification_token_record(user_id: int, token_str: str, expires_in_hours: int = 24) -> str:
    """
    Creates and stores a new verification token record in the database for a user.
    """
    session = get_session()
    try:
        expires_at = datetime.now(timezone.utc) + timedelta(hours=expires_in_hours)
        tok = VerificationToken(
            user_id=user_id,
            token=token_str,
            expires_at=expires_at,
            is_used=False,
        )
        session.add(tok)
        session.commit()
        return token_str
    except SQLAlchemyError as e:
        session.rollback()
        raise AuthError("Failed to store verification token in database.") from e
    finally:
        session.close()


def activate_user_account(token_str: str) -> tuple:
    """
    FR5: Activate User Account.
    Updates user account status from 'inactive' to 'active' upon email verification.

    Process:
      1. Validate token existence and expiry.
      2. Retrieve associated user account.
      3. Ensure token has not already been used (single-use token rule).
      4. Update account status to 'active' and record activation timestamp (activated_at).
      5. Mark token as used.

    :param token_str: Verification token string
    :return: tuple (success: bool, message: str)
    """
    if not token_str or not str(token_str).strip():
        return False, "Verification token is required."

    session = get_session()
    try:
        tok_record = session.query(VerificationToken).filter(
            VerificationToken.token == token_str.strip()
        ).first()

        if not tok_record:
            return False, "Invalid verification token."

        if tok_record.is_used:
            return False, "This verification token has already been used."

        # Check expiry
        now = datetime.now(timezone.utc)
        exp = tok_record.expires_at
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)

        if now > exp:
            return False, "Verification token has expired. Please request a new verification link."

        # Retrieve user account
        user = session.query(User).filter(User.user_id == tok_record.user_id).first()
        if not user:
            return False, "Associated user account not found."

        # Update status to 'active' and record activation timestamp
        user.status = "active"
        user.activated_at = now

        # Mark token as used (single-use rule)
        tok_record.is_used = True
        tok_record.used_at = now

        session.commit()
        return True, "Account successfully activated! You can log in immediately."
    except SQLAlchemyError as e:
        session.rollback()
        return False, "Database error occurred during account activation."
    finally:
        session.close()


def verify_account_activation_status(email: str) -> dict:
    """
    FR7: Verify Account Activation Status.
    Checks whether the user account associated with the given email has been activated.

    Business Rules:
      1. Only active accounts can proceed to login.
      2. Inactive accounts must be prompted to verify email.
      3. Display appropriate message for inactive accounts.

    :param email: User email address
    :return: dict with keys 'exists': bool, 'status': str, 'is_active': bool, 'message': str
    """
    if not email or not str(email).strip():
        return {
            "exists": False,
            "status": "invalid",
            "is_active": False,
            "message": "Email address is required."
        }

    session = get_session()
    try:
        cleaned_email = str(email).strip().lower()
        user = session.query(User).filter(
            func.lower(User.email) == cleaned_email
        ).first()

        if not user:
            return {
                "exists": False,
                "status": "not_found",
                "is_active": False,
                "message": "No account found with this email address."
            }

        is_active = (user.status == "active")
        if is_active:
            msg = "Account is active and ready for login."
        else:
            msg = "Account is inactive. Please check your email inbox and click the verification link to activate your account."

        return {
            "exists": True,
            "status": user.status,
            "is_active": is_active,
            "message": msg
        }
    except SQLAlchemyError as e:
        session.rollback()
        logger.error(f"Database error while checking activation status for '{email}': {e}")
        return {
            "exists": False,
            "status": "error",
            "is_active": False,
            "message": "Database query error occurred while checking activation status."
        }
    finally:
        session.close()


def validate_login_credentials(email: str, password: str) -> dict:
    """
    FR6: Validate Login Credentials.
    Verifies that provided email and password match a registered user account.

    Business Rules:
      1. Password comparison uses secure bcrypt hashing.
      2. Failed login attempts are logged.
      3. Account lockout after multiple failed attempts (default 5 attempts -> 15 min lock).
      4. Email comparison is case-insensitive.

    :param email: User email
    :param password: Plain text password
    :return: dict with keys 'success': bool, 'user_data': dict or None, 'message': str
    """
    is_valid, errors = validate_login(email, password)
    if not is_valid:
        msg = " ".join(errors)
        logger.warning(f"Login validation failed for input '{email}': {msg}")
        return {"success": False, "user_data": None, "message": msg}

    session = get_session()
    try:
        cleaned_email = str(email).strip().lower()
        user = session.query(User).filter(
            func.lower(User.email) == cleaned_email
        ).first()

        if not user:
            logger.warning(f"Failed login attempt: Account for email '{cleaned_email}' not found.")
            return {"success": False, "user_data": None, "message": "Invalid email or password."}

        # Check account lockout
        now = datetime.now(timezone.utc)
        if user.lockout_until:
            lockout_time = user.lockout_until
            if lockout_time.tzinfo is None:
                lockout_time = lockout_time.replace(tzinfo=timezone.utc)

            if now < lockout_time:
                remaining_mins = int((lockout_time - now).total_seconds() / 60) + 1
                msg = f"Account is temporarily locked due to multiple failed login attempts. Please try again in {remaining_mins} minute(s)."
                logger.warning(f"Locked account login attempt for '{cleaned_email}' (Locked until {lockout_time})")
                return {"success": False, "user_data": None, "message": msg}
            else:
                # Lockout period expired; reset counters
                user.failed_login_attempts = 0
                user.lockout_until = None

        # Check account status
        if user.status != "active":
            logger.warning(f"Login attempt for inactive user '{cleaned_email}' (Status: {user.status})")
            return {"success": False, "user_data": None, "message": "Account is not active. Please verify your email or contact support."}

        # Compare hashed password securely via bcrypt
        if not verify_password(password, user.password_hash):
            user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
            if user.failed_login_attempts >= MAX_FAILED_LOGIN_ATTEMPTS:
                user.lockout_until = now + timedelta(minutes=LOCKOUT_DURATION_MINUTES)
                session.commit()
                msg = f"Account locked out due to {MAX_FAILED_LOGIN_ATTEMPTS} consecutive failed login attempts. Try again after {LOCKOUT_DURATION_MINUTES} minutes."
                logger.error(f"SECURITY ALERT: Account '{cleaned_email}' locked out due to {MAX_FAILED_LOGIN_ATTEMPTS} failed attempts.")
                return {"success": False, "user_data": None, "message": msg}
            else:
                session.commit()
                logger.warning(f"Failed login attempt for '{cleaned_email}' (Attempt {user.failed_login_attempts}/{MAX_FAILED_LOGIN_ATTEMPTS})")
                return {"success": False, "user_data": None, "message": "Invalid email or password."}

        # Successful login: reset failed attempts counter
        user.failed_login_attempts = 0
        user.lockout_until = None
        session.commit()

        logger.info(f"Successful login for user '{cleaned_email}' (User ID: {user.user_id})")

        preferred_crops = user.profile.preferred_crops if user.profile else ""
        user_data = {
            "user_id": user.user_id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "user_type": user.user_type,
            "created_at": user.created_at,
            "preferred_crops": preferred_crops or "",
        }
        return {"success": True, "user_data": user_data, "message": "Login successful."}

    except SQLAlchemyError as e:
        session.rollback()
        logger.error(f"Database error during login for '{email}': {e}")
        return {"success": False, "user_data": None, "message": "Database query error during login."}
    finally:
        session.close()


def login_user(email, password):
    result = validate_login_credentials(email, password)
    if not result["success"]:
        raise AuthError(result["message"])
    return result["user_data"]


VALID_USER_ROLES = ("Farmer", "Trader", "Policymaker")

ROLE_REDIRECT_ROUTES = {
    "Farmer": "dashboard",
    "Trader": "market",
    "Policymaker": "insights",
}


def retrieve_user_role(user_id: int) -> str:
    """
    FR9: Retrieve User Role.
    Identifies and retrieves the user's role from their account information in the database.

    Business Rules:
      1. User role determines dashboard access and features.
      2. Role must be one of predefined types (Farmer, Trader, Policymaker).
      3. Role-based redirection after login.

    :param user_id: Unique user ID
    :return: User role string ("Farmer", "Trader", or "Policymaker")
    :raises AuthError: If user is not found, role is invalid, or database query fails.
    """
    if not user_id:
        raise AuthError("User ID is required to retrieve user role.")

    session = get_session()
    try:
        user = session.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise AuthError(f"User with ID {user_id} not found.")

        role = user.user_type
        if not role or role not in VALID_USER_ROLES:
            raise AuthError(f"Invalid user role '{role}' for user ID {user_id}. Role must be one of {VALID_USER_ROLES}.")

        return role
    except SQLAlchemyError as e:
        session.rollback()
        logger.error(f"Database error while retrieving role for user_id {user_id}: {e}")
        raise AuthError("Database query error occurred while retrieving user role.") from e
    finally:
        session.close()


def get_role_based_redirection(user_role: str) -> str:
    """
    FR9: Role-based Redirection after Login.
    Returns the target dashboard screen/route based on the user's role.

    :param user_role: User role string ("Farmer", "Trader", "Policymaker")
    :return: Screen route string ("dashboard" / "market" / "insights")
    :raises AuthError: If user_role is invalid.
    """
    if not user_role or user_role not in ROLE_REDIRECT_ROUTES:
        raise AuthError(f"Invalid user role '{user_role}'. Cannot determine redirection route.")
    return ROLE_REDIRECT_ROUTES[user_role]


SCREEN_ACCESS_RULES = {
    "dashboard": ["Farmer"],
    "market": ["Trader"],
    "insights": ["Policymaker"],
    "profile": ["Farmer", "Trader", "Policymaker"],
    "edit_profile": ["Farmer", "Trader", "Policymaker"],
    "settings": ["Farmer", "Trader", "Policymaker"],
}

ROLE_FEATURE_DESCRIPTIONS = {
    "Farmer": ["Crop Production Tracking", "Crop Recommendations", "Price Drop Alerts"],
    "Trader": ["Market Price Analytics", "Wholesale & Retail Trends", "Supply Shortage Alerts"],
    "Policymaker": ["Aggregated National Data", "Supply/Shortage Forecasting", "Policy Impact Insights"],
}


def redirect_to_role_dashboard(user_role: str, session_token: str = None) -> dict:
    """
    FR10: Redirect to Role-Based Dashboard.
    Directs authenticated users to their appropriate dashboard based on user role and session token.

    Business Rules:
      1. Farmers see crop-focused features (dashboard screen).
      2. Traders see market analytics (market screen).
      3. Policymakers see aggregated data (insights screen).
      4. Unauthorized access to other dashboards is prevented.

    :param user_role: User role ("Farmer", "Trader", "Policymaker")
    :param session_token: Cryptographically secure session token string
    :return: dict with keys 'success': bool, 'target_screen': str, 'user_role': str, 'features': list[str], 'message': str
    """
    if not user_role or user_role not in ROLE_REDIRECT_ROUTES:
        raise AuthError(f"Unauthorized or invalid user role '{user_role}'. Access denied.")

    target_screen = ROLE_REDIRECT_ROUTES[user_role]
    features = ROLE_FEATURE_DESCRIPTIONS.get(user_role, [])

    return {
        "success": True,
        "target_screen": target_screen,
        "user_role": user_role,
        "session_token": session_token,
        "features": features,
        "message": f"Successfully redirected {user_role} to {target_screen} dashboard.",
    }


def check_dashboard_access(user_role: str, target_screen: str) -> bool:
    """
    FR10: Prevents unauthorized access to role-restricted dashboards.

    :param user_role: Role of the requesting user
    :param target_screen: Screen route requested
    :return: True if authorized, False otherwise
    """
    allowed_roles = SCREEN_ACCESS_RULES.get(target_screen)
    if not allowed_roles:
        return True  # Unrestricted screen (e.g. login, register)
    return user_role in allowed_roles
