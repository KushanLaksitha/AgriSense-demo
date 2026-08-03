import unittest
from datetime import datetime, timezone, timedelta
from unittest.mock import MagicMock, patch
from sqlalchemy.exc import SQLAlchemyError
from services.auth_service import (
    check_email_exists, is_email_unique, create_user_account,
    activate_user_account, create_verification_token_record,
    validate_login_credentials, verify_account_activation_status,
    retrieve_user_role, get_role_based_redirection,
    redirect_to_role_dashboard, check_dashboard_access, login_user, AuthError
)
from utils.security import hash_password


class TestCheckEmailUniqueness(unittest.TestCase):
    @patch("services.auth_service.get_session")
    def test_email_exists_case_insensitive(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session
        
        mock_user = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user

        self.assertTrue(check_email_exists("test@example.com"))
        self.assertTrue(check_email_exists("TEST@EXAMPLE.COM"))
        self.assertFalse(is_email_unique("Test@Example.com"))

    @patch("services.auth_service.get_session")
    def test_email_does_not_exist(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session
        mock_session.query.return_value.filter.return_value.first.return_value = None

        self.assertFalse(check_email_exists("newuser@example.com"))
        self.assertTrue(is_email_unique("newuser@example.com"))

    @patch("services.auth_service.get_session")
    def test_db_error_handled_gracefully(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session
        mock_session.query.side_effect = SQLAlchemyError("Database connection lost")

        with self.assertRaises(AuthError) as ctx:
            check_email_exists("error@example.com")
        self.assertIn("Database query error occurred", str(ctx.exception))


class TestCreateUserAccount(unittest.TestCase):
    @patch("services.auth_service.get_session")
    def test_create_user_account_defaults_to_inactive(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        def set_user_id(obj):
            if hasattr(obj, "user_id"):
                obj.user_id = 101

        mock_session.flush.side_effect = lambda: set_user_id(mock_session.add.call_args_list[0][0][0])

        user_id = create_user_account(
            first_name="Nimal",
            last_name="Silva",
            email="nimal@example.com",
            user_type="Farmer",
            password_hash="$2b$12$hashedpasswordexample",
        )

        self.assertEqual(user_id, 101)
        mock_session.add.assert_called()
        mock_session.commit.assert_called_once()

        created_user_arg = mock_session.add.call_args_list[0][0][0]
        self.assertEqual(created_user_arg.first_name, "Nimal")
        self.assertEqual(created_user_arg.last_name, "Silva")
        self.assertEqual(created_user_arg.email, "nimal@example.com")
        self.assertEqual(created_user_arg.user_type, "Farmer")
        self.assertEqual(created_user_arg.status, "inactive")
        self.assertEqual(created_user_arg.password_hash, "$2b$12$hashedpasswordexample")

    @patch("services.auth_service.get_session")
    def test_create_user_account_db_error(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session
        mock_session.commit.side_effect = SQLAlchemyError("Insert failed")

        with self.assertRaises(AuthError) as ctx:
            create_user_account(
                first_name="Nimal",
                last_name="Silva",
                email="nimal@example.com",
                user_type="Farmer",
                password_hash="$2b$12$hashedpasswordexample",
            )
        self.assertIn("Database error occurred while creating user account", str(ctx.exception))


class TestActivateUserAccount(unittest.TestCase):
    @patch("services.auth_service.get_session")
    def test_activate_user_account_success(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        mock_tok = MagicMock()
        mock_tok.token = "valid_token_123"
        mock_tok.user_id = 55
        mock_tok.is_used = False
        mock_tok.expires_at = datetime.now(timezone.utc) + timedelta(hours=10)

        mock_user = MagicMock()
        mock_user.user_id = 55
        mock_user.status = "inactive"

        mock_session.query.return_value.filter.return_value.first.side_effect = [mock_tok, mock_user]

        success, message = activate_user_account("valid_token_123")

        self.assertTrue(success)
        self.assertIn("successfully activated", message.lower())
        self.assertEqual(mock_user.status, "active")
        self.assertTrue(mock_tok.is_used)
        self.assertIsNotNone(mock_user.activated_at)
        mock_session.commit.assert_called_once()

    @patch("services.auth_service.get_session")
    def test_activate_user_already_used_token(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        mock_tok = MagicMock()
        mock_tok.is_used = True

        mock_session.query.return_value.filter.return_value.first.return_value = mock_tok

        success, message = activate_user_account("used_token_123")

        self.assertFalse(success)
        self.assertIn("already been used", message)

    @patch("services.auth_service.get_session")
    def test_activate_user_expired_token(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        mock_tok = MagicMock()
        mock_tok.is_used = False
        mock_tok.expires_at = datetime.now(timezone.utc) - timedelta(hours=2)

        mock_session.query.return_value.filter.return_value.first.return_value = mock_tok

        success, message = activate_user_account("expired_token_123")

        self.assertFalse(success)
        self.assertIn("has expired", message)

    @patch("services.auth_service.get_session")
    def test_activate_user_invalid_token(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        mock_session.query.return_value.filter.return_value.first.return_value = None

        success, message = activate_user_account("nonexistent_token")

        self.assertFalse(success)
        self.assertIn("Invalid verification token", message)


class TestValidateLoginCredentials(unittest.TestCase):
    @patch("services.auth_service.get_session")
    def test_login_success(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        pw_hash = hash_password("CorrectPass123")
        mock_user = MagicMock()
        mock_user.user_id = 42
        mock_user.first_name = "Kamal"
        mock_user.last_name = "Fernando"
        mock_user.email = "kamal@example.com"
        mock_user.password_hash = pw_hash
        mock_user.user_type = "Farmer"
        mock_user.status = "active"
        mock_user.lockout_until = None
        mock_user.failed_login_attempts = 2

        mock_session.query.return_value.filter.return_value.first.return_value = mock_user

        result = validate_login_credentials("KAMAL@EXAMPLE.COM", "CorrectPass123")

        self.assertTrue(result["success"])
        self.assertEqual(result["user_data"]["user_id"], 42)
        self.assertEqual(result["user_data"]["first_name"], "Kamal")
        self.assertEqual(mock_user.failed_login_attempts, 0)
        mock_session.commit.assert_called_once()

    @patch("services.auth_service.get_session")
    def test_failed_password_increments_attempts(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        pw_hash = hash_password("CorrectPass123")
        mock_user = MagicMock()
        mock_user.email = "kamal@example.com"
        mock_user.password_hash = pw_hash
        mock_user.status = "active"
        mock_user.lockout_until = None
        mock_user.failed_login_attempts = 1

        mock_session.query.return_value.filter.return_value.first.return_value = mock_user

        result = validate_login_credentials("kamal@example.com", "WrongPass123")

        self.assertFalse(result["success"])
        self.assertEqual(mock_user.failed_login_attempts, 2)
        self.assertEqual(result["message"], "Invalid email or password.")

    @patch("services.auth_service.get_session")
    def test_account_lockout_after_max_failed_attempts(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        pw_hash = hash_password("CorrectPass123")
        mock_user = MagicMock()
        mock_user.email = "kamal@example.com"
        mock_user.password_hash = pw_hash
        mock_user.status = "active"
        mock_user.lockout_until = None
        mock_user.failed_login_attempts = 4

        mock_session.query.return_value.filter.return_value.first.return_value = mock_user

        result = validate_login_credentials("kamal@example.com", "WrongPass123")

        self.assertFalse(result["success"])
        self.assertEqual(mock_user.failed_login_attempts, 5)
        self.assertIsNotNone(mock_user.lockout_until)
        self.assertIn("locked out", result["message"].lower())

    @patch("services.auth_service.get_session")
    def test_locked_account_blocks_login(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        mock_user = MagicMock()
        mock_user.email = "kamal@example.com"
        mock_user.status = "active"
        mock_user.lockout_until = datetime.now(timezone.utc) + timedelta(minutes=10)

        mock_session.query.return_value.filter.return_value.first.return_value = mock_user

        result = validate_login_credentials("kamal@example.com", "CorrectPass123")

        self.assertFalse(result["success"])
        self.assertIn("temporarily locked", result["message"].lower())


class TestVerifyAccountActivationStatus(unittest.TestCase):
    @patch("services.auth_service.get_session")
    def test_verify_active_account(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        mock_user = MagicMock()
        mock_user.email = "active@example.com"
        mock_user.status = "active"

        mock_session.query.return_value.filter.return_value.first.return_value = mock_user

        result = verify_account_activation_status("ACTIVE@EXAMPLE.COM")

        self.assertTrue(result["exists"])
        self.assertTrue(result["is_active"])
        self.assertEqual(result["status"], "active")
        self.assertIn("ready for login", result["message"])

    @patch("services.auth_service.get_session")
    def test_verify_inactive_account(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        mock_user = MagicMock()
        mock_user.email = "inactive@example.com"
        mock_user.status = "inactive"

        mock_session.query.return_value.filter.return_value.first.return_value = mock_user

        result = verify_account_activation_status("inactive@example.com")

        self.assertTrue(result["exists"])
        self.assertFalse(result["is_active"])
        self.assertEqual(result["status"], "inactive")
        self.assertIn("activate your account", result["message"])

    @patch("services.auth_service.get_session")
    def test_verify_nonexistent_account(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session
        mock_session.query.return_value.filter.return_value.first.return_value = None

        result = verify_account_activation_status("unknown@example.com")

        self.assertFalse(result["exists"])
        self.assertFalse(result["is_active"])
        self.assertEqual(result["status"], "not_found")
        self.assertIn("No account found", result["message"])


class TestRetrieveUserRole(unittest.TestCase):
    @patch("services.auth_service.get_session")
    def test_retrieve_valid_roles(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session

        for role_name in ["Farmer", "Trader", "Policymaker"]:
            mock_user = MagicMock()
            mock_user.user_type = role_name
            mock_session.query.return_value.filter.return_value.first.return_value = mock_user

            retrieved = retrieve_user_role(100)
            self.assertEqual(retrieved, role_name)

    @patch("services.auth_service.get_session")
    def test_retrieve_role_nonexistent_user(self, mock_get_session):
        mock_session = MagicMock()
        mock_get_session.return_value = mock_session
        mock_session.query.return_value.filter.return_value.first.return_value = None

        with self.assertRaises(AuthError) as ctx:
            retrieve_user_role(9999)
        self.assertIn("not found", str(ctx.exception))

    def test_role_based_redirection_routes(self):
        self.assertEqual(get_role_based_redirection("Farmer"), "dashboard")
        self.assertEqual(get_role_based_redirection("Trader"), "market")
        self.assertEqual(get_role_based_redirection("Policymaker"), "insights")

        with self.assertRaises(AuthError):
            get_role_based_redirection("InvalidRole")


class TestRedirectToRoleBasedDashboard(unittest.TestCase):
    def test_redirect_farmer_to_dashboard(self):
        res = redirect_to_role_dashboard("Farmer", session_token="token_abc")
        self.assertTrue(res["success"])
        self.assertEqual(res["target_screen"], "dashboard")
        self.assertIn("Crop Production Tracking", res["features"])

    def test_redirect_trader_to_market(self):
        res = redirect_to_role_dashboard("Trader", session_token="token_xyz")
        self.assertTrue(res["success"])
        self.assertEqual(res["target_screen"], "market")
        self.assertIn("Market Price Analytics", res["features"])

    def test_redirect_policymaker_to_insights(self):
        res = redirect_to_role_dashboard("Policymaker", session_token="token_123")
        self.assertTrue(res["success"])
        self.assertEqual(res["target_screen"], "insights")
        self.assertIn("Aggregated National Data", res["features"])

    def test_unauthorized_dashboard_access_control(self):
        # Farmer allowed for dashboard, blocked for market and insights
        self.assertTrue(check_dashboard_access("Farmer", "dashboard"))
        self.assertFalse(check_dashboard_access("Farmer", "market"))
        self.assertFalse(check_dashboard_access("Farmer", "insights"))

        # Trader allowed for market, blocked for dashboard and insights
        self.assertTrue(check_dashboard_access("Trader", "market"))
        self.assertFalse(check_dashboard_access("Trader", "dashboard"))
        self.assertFalse(check_dashboard_access("Trader", "insights"))

        # Policymaker allowed for insights, blocked for dashboard and market
        self.assertTrue(check_dashboard_access("Policymaker", "insights"))
        self.assertFalse(check_dashboard_access("Policymaker", "dashboard"))
        self.assertFalse(check_dashboard_access("Policymaker", "market"))

        # All roles allowed for common screens
        self.assertTrue(check_dashboard_access("Farmer", "profile"))
        self.assertTrue(check_dashboard_access("Trader", "settings"))

    def test_invalid_role_redirection_throws_error(self):
        with self.assertRaises(AuthError) as ctx:
            redirect_to_role_dashboard("UnknownRole")
        self.assertIn("Unauthorized or invalid user role", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
