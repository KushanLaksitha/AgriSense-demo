"""
AgriSense - Security Helpers
NFR12: passwords hashed with bcrypt, min 10 salt rounds.
FR4: Verification token generation with 24-hour expiration.
"""

import bcrypt
import hmac
import hashlib
import time
import secrets
from config import SECRET_KEY, TOKEN_EXPIRATION_HOURS

SALT_ROUNDS = 12


def hash_password(plain_password: str) -> str:
    salt = bcrypt.gensalt(rounds=SALT_ROUNDS)
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"), hashed_password.encode("utf-8")
        )
    except (ValueError, TypeError):
        return False


def generate_verification_token(email: str, expires_in_hours: int = TOKEN_EXPIRATION_HOURS) -> str:
    """
    Generates a secure, timestamped verification token for an email.
    Token expires after specified hours (defaults to 24 hours per FR4).

    :param email: User email address
    :param expires_in_hours: Token lifetime in hours (default 24)
    :return: Unique token string
    """
    expires_at = int(time.time()) + (expires_in_hours * 3600)
    nonce = secrets.token_hex(8)
    msg = f"{email}:{expires_at}:{nonce}".encode("utf-8")
    sig = hmac.new(SECRET_KEY.encode("utf-8"), msg, hashlib.sha256).hexdigest()
    return f"{expires_at}.{nonce}.{sig}"


def verify_verification_token(email: str, token: str) -> bool:
    """
    Validates token signature and checks if token has expired (24-hour expiration limit).

    :param email: User email address
    :param token: Verification token string
    :return: True if valid and not expired, False otherwise
    """
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return False
        exp_timestamp_str, nonce, sig = parts
        exp_timestamp = int(exp_timestamp_str)

        # Check expiration (24-hour limit)
        if time.time() > exp_timestamp:
            return False

        # Verify HMAC signature
        msg = f"{email}:{exp_timestamp}:{nonce}".encode("utf-8")
        expected_sig = hmac.new(SECRET_KEY.encode("utf-8"), msg, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected_sig, sig)
    except Exception:
        return False
