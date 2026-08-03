"""
AgriSense - Application Configuration
Database connection settings, SMTP configuration, security lockout, and session settings.
"""

import os

# Database Settings
DB_HOST = os.getenv("AGRISENSE_DB_HOST", "localhost")
DB_PORT = os.getenv("AGRISENSE_DB_PORT", "3306")
DB_USER = os.getenv("AGRISENSE_DB_USER", "root")
DB_PASSWORD = os.getenv("AGRISENSE_DB_PASSWORD", "root")
DB_NAME = os.getenv("AGRISENSE_DB_NAME", "agrisense")

DB_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    "?charset=utf8mb4"
)

# SMTP / Email Configuration (FR4)
SMTP_HOST = os.getenv("AGRISENSE_SMTP_HOST", "")
SMTP_PORT = int(os.getenv("AGRISENSE_SMTP_PORT", "587"))
SMTP_USER = os.getenv("AGRISENSE_SMTP_USER", "")
SMTP_PASSWORD = os.getenv("AGRISENSE_SMTP_PASSWORD", "")
SMTP_USE_TLS = os.getenv("AGRISENSE_SMTP_USE_TLS", "True").lower() == "true"

# Verification Token & Link Settings
VERIFICATION_BASE_URL = os.getenv("AGRISENSE_VERIFY_URL", "https://agrisense.app/verify")
TOKEN_EXPIRATION_HOURS = 24
SECRET_KEY = os.getenv("AGRISENSE_SECRET_KEY", "agrisense_secret_verification_key_2026")

# Security / Account Lockout Settings (FR6)
MAX_FAILED_LOGIN_ATTEMPTS = int(os.getenv("AGRISENSE_MAX_FAILED_LOGINS", "5"))
LOCKOUT_DURATION_MINUTES = int(os.getenv("AGRISENSE_LOCKOUT_MINUTES", "15"))

# Session Management Settings (FR8)
SESSION_INACTIVITY_TIMEOUT_MINUTES = int(os.getenv("AGRISENSE_SESSION_TIMEOUT", "30"))
