"""
AgriSense - Session Management Service
Implements:
  FR8  Create User Session
Process:
  1. Generate cryptographically secure unique session token.
  2. Enforce 'One active session per user' rule.
  3. Store session data securely (user_id, role, login_time, ip_address).
  4. Set session expiry time (30 minutes of inactivity).
  5. Return session token.
"""

import secrets
import logging
from datetime import datetime, timezone, timedelta
from sqlalchemy.exc import SQLAlchemyError

from config import SESSION_INACTIVITY_TIMEOUT_MINUTES
from database.db_manager import get_session
from database.models import UserSession, User

logger = logging.getLogger("agrisense.session")
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("[%(asctime)s] %(levelname)s - %(name)s: %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
logger.setLevel(logging.INFO)


class SessionError(Exception):
    pass


def create_user_session(user_id: int, user_role: str, login_time: datetime = None, ip_address: str = "127.0.0.1") -> str:
    """
    FR8: Create User Session.
    Establishes a secure session for authenticated users.

    Business Rules:
      1. Session token must be cryptographically secure (secrets.token_urlsafe).
      2. Session expires after 30 minutes of inactivity.
      3. Session data must be stored securely.
      4. One active session per user (replaces/deactivates prior active sessions).

    :param user_id: ID of the authenticated user
    :param user_role: Role of the user (e.g. Farmer / Trader / Policymaker)
    :param login_time: Timestamp of login (defaults to current UTC time)
    :param ip_address: IP address of client (defaults to '127.0.0.1')
    :return: Cryptographically secure session token string
    :raises SessionError: If database error occurs during creation.
    """
    if not user_id:
        raise SessionError("User ID is required to create a session.")

    if not user_role or not str(user_role).strip():
        raise SessionError("User role is required to create a session.")

    if login_time is None:
        login_time = datetime.now(timezone.utc)
    elif login_time.tzinfo is None:
        login_time = login_time.replace(tzinfo=timezone.utc)

    # Cryptographically secure 256-bit token
    session_token = secrets.token_urlsafe(32)
    expires_at = login_time + timedelta(minutes=SESSION_INACTIVITY_TIMEOUT_MINUTES)

    session = get_session()
    try:
        # Check user exists
        user = session.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise SessionError(f"User with ID {user_id} does not exist.")

        # Business Rule: One active session per user - invalidate existing active sessions
        active_sessions = session.query(UserSession).filter(
            UserSession.user_id == user_id,
            UserSession.is_active == True
        ).all()
        for s in active_sessions:
            s.is_active = False

        # Store session record in database
        new_session = UserSession(
            user_id=user_id,
            session_token=session_token,
            user_role=user_role.strip(),
            ip_address=ip_address or "127.0.0.1",
            login_time=login_time,
            last_activity=login_time,
            expires_at=expires_at,
            is_active=True,
        )
        session.add(new_session)
        session.commit()

        logger.info(f"Created secure active session for user_id={user_id} (Role: {user_role}, Token: {session_token[:8]}...)")
        return session_token

    except SQLAlchemyError as e:
        session.rollback()
        logger.error(f"Failed to create session for user_id={user_id}: {e}")
        raise SessionError("Database error occurred while creating user session.") from e
    finally:
        session.close()


def validate_session(session_token: str) -> tuple:
    """
    Validates a session token, checking activity timeout (30 minutes) and active flag.
    If valid, updates last_activity and extends expires_at by 30 minutes.

    :param session_token: Session token string
    :return: (is_valid: bool, session_data: dict | None, message: str)
    """
    if not session_token or not str(session_token).strip():
        return False, None, "Session token is required."

    session = get_session()
    try:
        s_record = session.query(UserSession).filter(
            UserSession.session_token == session_token.strip()
        ).first()

        if not s_record or not s_record.is_active:
            return False, None, "Session is invalid or has been logged out."

        now = datetime.now(timezone.utc)
        exp = s_record.expires_at
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)

        # Check 30-minute inactivity expiration
        if now > exp:
            s_record.is_active = False
            session.commit()
            return False, None, "Session has expired due to 30 minutes of inactivity. Please log in again."

        # Touch last_activity and extend expiration
        s_record.last_activity = now
        s_record.expires_at = now + timedelta(minutes=SESSION_INACTIVITY_TIMEOUT_MINUTES)
        session.commit()

        session_data = {
            "session_id": s_record.session_id,
            "user_id": s_record.user_id,
            "user_role": s_record.user_role,
            "ip_address": s_record.ip_address,
            "login_time": s_record.login_time,
            "last_activity": s_record.last_activity,
            "expires_at": s_record.expires_at,
        }
        return True, session_data, "Session is valid."

    except SQLAlchemyError as e:
        session.rollback()
        logger.error(f"Database error during session validation: {e}")
        return False, None, "Database error during session validation."
    finally:
        session.close()


def terminate_session(session_token: str) -> bool:
    """
    Terminates / deactivates a session (log out).
    """
    if not session_token:
        return False

    session = get_session()
    try:
        s_record = session.query(UserSession).filter(
            UserSession.session_token == session_token.strip()
        ).first()
        if s_record:
            s_record.is_active = False
            session.commit()
            return True
        return False
    except SQLAlchemyError:
        session.rollback()
        return False
    finally:
        session.close()
