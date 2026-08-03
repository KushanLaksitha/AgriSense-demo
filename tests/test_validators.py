import unittest
from utils.validators import validate_registration, is_valid_email, is_strong_password


class TestValidateRegistration(unittest.TestCase):
    def test_valid_registration(self):
        is_valid, errors = validate_registration(
            first_name="Kamal",
            last_name="Perera",
            email="kamal@example.com",
            user_type="Farmer",
            district="Colombo",
            password="Password123",
            confirm_password="Password123"
        )
        self.assertTrue(is_valid)
        self.assertEqual(len(errors), 0)

    def test_empty_fields(self):
        is_valid, errors = validate_registration("", "", "", "", "", "", "")
        self.assertFalse(is_valid)
        self.assertIn("First name is required.", errors)
        self.assertIn("Last name is required.", errors)
        self.assertIn("Email is required.", errors)
        self.assertIn("User type is required.", errors)
        self.assertIn("District/Region is required.", errors)
        self.assertIn("Password is required.", errors)
        self.assertIn("Confirm Password is required.", errors)

    def test_invalid_email_format(self):
        is_valid, errors = validate_registration(
            "Kamal", "Perera", "invalid-email-format", "Farmer", "Colombo", "Password123", "Password123"
        )
        self.assertFalse(is_valid)
        self.assertIn("Email must follow standard format.", errors)

    def test_invalid_user_type(self):
        is_valid, errors = validate_registration(
            "Kamal", "Perera", "kamal@example.com", "Administrator", "Colombo", "Password123", "Password123"
        )
        self.assertFalse(is_valid)
        self.assertIn("User type must be Farmer, Trader, or Policymaker.", errors)

    def test_weak_passwords(self):
        # Too short
        is_valid, errors = validate_registration(
            "Kamal", "Perera", "kamal@example.com", "Farmer", "Colombo", "Pass1", "Pass1"
        )
        self.assertFalse(is_valid)
        self.assertIn("Password must be at least 8 characters with uppercase, lowercase, and numbers.", errors)

        # Missing uppercase
        is_valid, errors = validate_registration(
            "Kamal", "Perera", "kamal@example.com", "Farmer", "Colombo", "password123", "password123"
        )
        self.assertFalse(is_valid)

        # Missing lowercase
        is_valid, errors = validate_registration(
            "Kamal", "Perera", "kamal@example.com", "Farmer", "Colombo", "PASSWORD123", "PASSWORD123"
        )
        self.assertFalse(is_valid)

        # Missing numbers
        is_valid, errors = validate_registration(
            "Kamal", "Perera", "kamal@example.com", "Farmer", "Colombo", "PasswordOnly", "PasswordOnly"
        )
        self.assertFalse(is_valid)

    def test_password_mismatch(self):
        is_valid, errors = validate_registration(
            "Kamal", "Perera", "kamal@example.com", "Farmer", "Colombo", "Password123", "Password456"
        )
        self.assertFalse(is_valid)
        self.assertIn("Passwords do not match.", errors)


if __name__ == "__main__":
    unittest.main()
