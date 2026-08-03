import unittest
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch
from sqlalchemy.exc import SQLAlchemyError

from services.profile_service import retrieve_user_profile, ProfileError


class TestProfileService(unittest.TestCase):
    @patch("services.profile_service.get_session")
    def test_retrieve_user_profile_success(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        now = datetime.now(timezone.utc)
        mock_user = MagicMock()
        mock_user.user_id = 77
        mock_user.first_name = "Perera"
        mock_user.last_name = "Silva"
        mock_user.email = "perera@example.com"
        mock_user.user_type = "Farmer"
        mock_user.status = "active"
        mock_user.created_at = now
        mock_user.activated_at = now

        mock_profile = MagicMock()
        mock_profile.contact_number = "0771234567"
        mock_profile.preferred_crops = "Okra, Carrots"
        mock_profile.notification_settings = "all"
        
        mock_region = MagicMock()
        mock_region.district = "Matale"
        mock_region.region_name = "Matale Central"
        mock_profile.region = mock_region

        mock_user.profile = mock_profile
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user

        profile_data = retrieve_user_profile(user_id=77, requesting_user_id=77)

        self.assertIsNotNone(profile_data)
        self.assertEqual(profile_data["user_id"], 77)
        self.assertEqual(profile_data["first_name"], "Perera")
        self.assertEqual(profile_data["email"], "perera@example.com")
        self.assertEqual(profile_data["user_type"], "Farmer")
        self.assertEqual(profile_data["contact_number"], "0771234567")
        self.assertEqual(profile_data["district"], "Matale")
        self.assertEqual(profile_data["preferred_crops"], "Okra, Carrots")
        self.assertEqual(profile_data["notification_settings"], "all")

    def test_users_can_only_view_their_own_profile(self):
        with self.assertRaises(ProfileError) as ctx:
            retrieve_user_profile(user_id=77, requesting_user_id=88)
        self.assertIn("Users can only view their own profile", str(ctx.exception))

    @patch("services.profile_service.validate_session")
    def test_session_token_authentication_check(self, mock_validate_session):
        mock_validate_session.return_value = (False, None, "Session expired")
        with self.assertRaises(ProfileError) as ctx:
            retrieve_user_profile(user_id=77, session_token="invalid_token")
        self.assertIn("Authentication required", str(ctx.exception))

    @patch("services.profile_service.get_session")
    def test_nonexistent_user_profile(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session
        mock_session.query.return_value.filter.return_value.first.return_value = None

        with self.assertRaises(ProfileError) as ctx:
            retrieve_user_profile(user_id=999)
        self.assertIn("not found", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
