"""
AgriSense - Email Service
Implements:
  FR4  Send Verification Email
Process:
  1. Generate verification link with unique token.
  2. Compose email message (HTML & plain text with clickable activation link).
  3. Send email via SMTP server with retry mechanism.
  4. Log email status.
"""

import smtplib
import logging
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from config import (
    SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, SMTP_USE_TLS,
    VERIFICATION_BASE_URL
)

# Set up logging for email service
logger = logging.getLogger("agrisense.email")
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("[%(asctime)s] %(levelname)s - %(name)s: %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
logger.setLevel(logging.INFO)


def compose_verification_email(username: str, verification_token: str, base_url: str = None) -> tuple:
    """
    Composes verification link, subject, plain text body, and HTML body with a clickable link.

    :param username: Name of registered user
    :param verification_token: Unique verification token
    :param base_url: Optional override for base verification URL
    :return: (verification_link, subject, text_body, html_body)
    """
    url_base = base_url or VERIFICATION_BASE_URL
    verification_link = f"{url_base}?token={verification_token}"
    subject = "Verify Your AgriSense Account"

    text_body = (
        f"Hello {username},\n\n"
        "Thank you for registering with AgriSense.\n"
        "Please click the following link to verify your account:\n"
        f"{verification_link}\n\n"
        "Note: This link will expire in 24 hours.\n\n"
        "If you did not create an account, please ignore this email.\n\n"
        "Best regards,\nThe AgriSense Team"
    )

    html_body = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
</head>
<body style="font-family: Arial, sans-serif; background-color: #f4f6f8; padding: 20px;">
    <div style="max-width: 600px; margin: 0 auto; background: #ffffff; padding: 24px; border-radius: 8px; border: 1px solid #e0e0e0;">
        <h2 style="color: #2e7d32;">Welcome to AgriSense, {username}!</h2>
        <p style="color: #424242; font-size: 15px;">Thank you for creating an account. Please click the button below to verify your email address and activate your account:</p>
        <div style="text-align: center; margin: 28px 0;">
            <a href="{verification_link}" id="verify-email-btn" style="background-color: #2e7d32; color: #ffffff; padding: 12px 24px; text-decoration: none; border-radius: 4px; font-weight: bold; font-size: 16px; display: inline-block;">Verify My Account</a>
        </div>
        <p style="color: #757575; font-size: 13px;">Or copy and paste this link into your browser:</p>
        <p style="color: #1976d2; font-size: 13px; word-break: break-all;"><a href="{verification_link}">{verification_link}</a></p>
        <hr style="border: 0; border-top: 1px solid #eeeeee; margin: 20px 0;">
        <p style="color: #9e9e9e; font-size: 12px;">This link will expire in <strong>24 hours</strong>. If you did not register for AgriSense, please ignore this message.</p>
    </div>
</body>
</html>"""

    return verification_link, subject, text_body, html_body


def send_verification_email(user_email: str, username: str, verification_token: str,
                            max_retries: int = 3, retry_delay: float = 0.5,
                            smtp_client=None) -> dict:
    """
    FR4: Send Verification Email.
    Sends an email with account verification link to the registered user via SMTP server.
    Includes retry mechanism for failed sends and logs email sending status.

    :param user_email: Destination email address
    :param username: Name of the registered user
    :param verification_token: Unique verification token
    :param max_retries: Retry attempts for transient SMTP or connection failures
    :param retry_delay: Delay in seconds between retry attempts
    :param smtp_client: Optional injected SMTP client for testing
    :return: dict status: {'success': bool, 'link': str, 'message': str, 'attempts': int, 'smtp_delivered': bool}
    """
    verification_link, subject, text_body, html_body = compose_verification_email(
        username, verification_token
    )

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = SMTP_USER or "noreply@agrisense.app"
    msg["To"] = user_email

    msg.attach(MIMEText(text_body, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    logger.info(f"Initiating verification email sending to {user_email} (Username: {username})")

    # If mock/injected SMTP client provided, use it
    if smtp_client is not None:
        try:
            smtp_client.sendmail(msg["From"], [user_email], msg.as_string())
            status_msg = f"Successfully delivered verification email to {user_email}"
            logger.info(status_msg)
            return {
                "success": True,
                "link": verification_link,
                "message": status_msg,
                "attempts": 1,
                "smtp_delivered": True,
            }
        except Exception as e:
            err_msg = f"Failed to send email via injected client: {e}"
            logger.error(err_msg)
            return {
                "success": False,
                "link": verification_link,
                "message": err_msg,
                "attempts": 1,
                "smtp_delivered": False,
            }

    # If SMTP server host is not configured (offline / local dev mode)
    if not SMTP_HOST:
        offline_msg = f"SMTP_HOST not configured (offline mode). Verification link for {user_email}: {verification_link}"
        logger.warning(offline_msg)
        return {
            "success": True,
            "link": verification_link,
            "message": offline_msg,
            "attempts": 1,
            "smtp_delivered": False,
        }

    # Live SMTP send with retry mechanism
    attempt = 0
    last_error = None

    while attempt < max_retries:
        attempt += 1
        try:
            logger.info(f"Connecting to SMTP server {SMTP_HOST}:{SMTP_PORT} (Attempt {attempt}/{max_retries})")
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
                if SMTP_USE_TLS:
                    server.starttls()
                if SMTP_USER and SMTP_PASSWORD:
                    server.login(SMTP_USER, SMTP_PASSWORD)
                server.sendmail(msg["From"], [user_email], msg.as_string())

            success_msg = f"Verification email successfully sent to {user_email}"
            logger.info(success_msg)
            return {
                "success": True,
                "link": verification_link,
                "message": success_msg,
                "attempts": attempt,
                "smtp_delivered": True,
            }
        except (smtplib.SMTPException, OSError, TimeoutError, Exception) as e:
            last_error = str(e)
            logger.error(f"SMTP error on attempt {attempt}/{max_retries} for {user_email}: {e}")
            if attempt < max_retries:
                time.sleep(retry_delay)

    failed_msg = f"Email delivery failed after {max_retries} attempts. Last error: {last_error}"
    logger.error(failed_msg)
    return {
        "success": False,
        "link": verification_link,
        "message": failed_msg,
        "attempts": attempt,
        "smtp_delivered": False,
    }
