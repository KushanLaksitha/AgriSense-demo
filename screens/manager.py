"""
AgriSense - Custom Screen Manager
Implements FR10: Redirect to Role-Based Dashboard and Role Access Protection.
"""

from kivymd.uix.screenmanager import MDScreenManager
from services.auth_service import redirect_to_role_dashboard, check_dashboard_access
from utils.toast import show_message


class AgriSenseScreenManager(MDScreenManager):
    app = None  # set once in main.py after the App instance is created

    def route_to_dashboard(self, user_type: str, session_token: str = None):
        """
        FR10: Directs authenticated users to their appropriate role-based dashboard.
        """
        result = redirect_to_role_dashboard(user_type, session_token)
        self.current = result["target_screen"]

    def switch_to_screen(self, target_screen: str, user_type: str = None):
        """
        FR10: Switch to screen with role-based access control check.
        Prevents unauthorized access to role-restricted dashboards.
        """
        if user_type and not check_dashboard_access(user_type, target_screen):
            show_message(f"Access Denied: '{user_type}' role is not authorized to access '{target_screen}' dashboard.")
            return False
        self.current = target_screen
        return True
