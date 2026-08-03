import unittest
import time
from unittest.mock import MagicMock, patch
from utils.security import generate_verification_token, verify_verification_token
from services.email_service import compose_verification_email, send_verification_email


class TestEmailVerificationService(unittest.TestCase):
    def test_verification_token_expiration(self):
        email = "farmer@example.com"
        # Token with 24h validity
        token = generate_verification_token(email, expires_in_hours=24)
        self.assertTrue(verify_verification_token(email, token))

        # Token for different email should fail
        self.assertFalse(verify_verification_token("other@example.com", token))

        # Expired token (0 hours / past expiration)
        expired_token = generate_verification_token(email, expires_in_hours=-1)
        self.assertFalse(verify_verification_token(email, expired_token))

    def test_compose_verification_email(self):
        username = "Sunil Perera"
        token = "test_token_12345"
        link, subject, text_body, html_body = compose_verification_email(username, token)

        self.assertIn("token=test_token_12345", link)
        self.assertEqual(subject, "Verify Your AgriSense Account")
        self.assertIn(username, text_body)
        self.assertIn(link, text_body)
        self.assertIn("24 hours", text_body)
        # Clickable link in HTML body
        self.assertIn(f'href="{link}"', html_body)
        self.assertIn("Verify My Account", html_body)

    def test_send_verification_email_mock_success(self):
        mock_smtp = MagicMock()
        token = generate_verification_token("test@example.com")
        result = send_verification_email("test@example.com", "Test User", token, smtp_client=mock_smtp)

        self.assertTrue(result["success"])
        self.assertTrue(result["smtp_delivered"])
        self.assertEqual(result["attempts"], 1)
        mock_smtp.sendmail.assert_called_once()

    @patch("services.email_service.SMTP_HOST", "smtp.example.com")
    @patch("smtplib.SMTP")
    def test_retry_mechanism_on_smtp_unavailability(self, mock_smtp_cls):
        # Mock SMTP raising exception on connection
        mock_instance = MagicMock()
        mock_smtp_cls.return_value.__enter__.return_value = mock_instance
        mock_instance.sendmail.side_effect = Exception("SMTP server unavailable")

        token = generate_verification_token("farmer@example.com")
        result = send_verification_email(
            "farmer@example.com", "Farmer Joe", token, max_retries=3, retry_delay=0.01
        )

        self.assertFalse(result["success"])
        self.assertEqual(result["attempts"], 3)
        self.assertIn("SMTP server unavailable", result["message"])

    def test_offline_mode_fallback(self):
        token = generate_verification_token("offline@example.com")
        with patch("services.email_service.SMTP_HOST", ""):
            result = send_verification_email("offline@example.com", "Offline User", token)
            self.assertTrue(result["success"])
            self.assertFalse(result["smtp_delivered"])
            self.assertIn("offline mode", result["message"])


if __name__ == "__main__":
    unittest.main()
