import unittest
from datetime import datetime, timezone, timedelta
from unittest.mock import MagicMock, patch
from sqlalchemy.exc import SQLAlchemyError

from services.session_service import (
    create_user_session, validate_session, terminate_session, SessionError
)


class TestSessionService(unittest.TestCase):
    @patch("services.session_service.get_session")
    def test_create_user_session_success(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        mock_user = MagicMock()
        mock_user.user_id = 10
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_session.query.return_value.filter.return_value.all.return_value = []

        now = datetime.now(timezone.utc)
        token = create_user_session(user_id=10, user_role="Farmer", login_time=now, ip_address="192.168.1.50")

        self.assertIsNotNone(token)
        self.assertTrue(len(token) >= 32)
        mock_session.add.assert_called_once()
        mock_session.commit.assert_called_once()

        added_session = mock_session.add.call_args[0][0]
        self.assertEqual(added_session.user_id, 10)
        self.assertEqual(added_session.user_role, "Farmer")
        self.assertEqual(added_session.ip_address, "192.168.1.50")
        self.assertTrue(added_session.is_active)
        # Verify 30 min inactivity timeout
        exp_diff = added_session.expires_at - added_session.login_time
        self.assertEqual(int(exp_diff.total_seconds()), 1800)

    @patch("services.session_service.get_session")
    def test_one_active_session_per_user_rule(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        mock_user = MagicMock()
        mock_user.user_id = 15
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user

        # Existing active session
        old_session = MagicMock()
        old_session.is_active = True
        mock_session.query.return_value.filter.return_value.all.return_value = [old_session]

        token = create_user_session(user_id=15, user_role="Trader")

        self.assertFalse(old_session.is_active)  # Old session deactivated
        self.assertIsNotNone(token)

    @patch("services.session_service.get_session")
    def test_validate_active_session(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        now = datetime.now(timezone.utc)
        mock_s = MagicMock()
        mock_s.session_id = 1
        mock_s.user_id = 20
        mock_s.user_role = "Policymaker"
        mock_s.ip_address = "127.0.0.1"
        mock_s.login_time = now
        mock_s.last_activity = now
        mock_s.expires_at = now + timedelta(minutes=15)
        mock_s.is_active = True

        mock_session.query.return_value.filter.return_value.first.return_value = mock_s

        is_valid, s_data, msg = validate_session("valid_session_token")

        self.assertTrue(is_valid)
        self.assertIsNotNone(s_data)
        self.assertEqual(s_data["user_id"], 20)
        self.assertEqual(s_data["user_role"], "Policymaker")
        mock_session.commit.assert_called_once()

    @patch("services.session_service.get_session")
    def test_inactivity_timeout_expiration(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        now = datetime.now(timezone.utc)
        mock_s = MagicMock()
        mock_s.is_active = True
        # Expired 5 minutes ago (over 30 mins inactive)
        mock_s.expires_at = now - timedelta(minutes=5)

        mock_session.query.return_value.filter.return_value.first.return_value = mock_s

        is_valid, s_data, msg = validate_session("expired_session_token")

        self.assertFalse(is_valid)
        self.assertIsNone(s_data)
        self.assertFalse(mock_s.is_active)  # Marked inactive
        self.assertIn("30 minutes of inactivity", msg)

    @patch("services.session_service.get_session")
    def test_terminate_session(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        mock_s = MagicMock()
        mock_s.is_active = True
        mock_session.query.return_value.filter.return_value.first.return_value = mock_s

        result = terminate_session("some_active_token")

        self.assertTrue(result)
        self.assertFalse(mock_s.is_active)
        mock_session.commit.assert_called_once()


if __name__ == "__main__":
    unittest.main()
