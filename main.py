"""
AgriSense - Main Application Entry Point
AI-Driven Vegetable Production and Price Optimization System for Sri Lanka
(Python Kivy / KivyMD mobile app)

Run:
    pip install -r requirements.txt
    python main.py
"""

from kivymd.app import MDApp

from database.db_manager import init_db
from screens.manager import AgriSenseScreenManager
from screens.login_screen import LoginScreen
from screens.register_screen import RegisterScreen
from screens.dashboard_screen import DashboardScreen
from screens.market_screen import MarketScreen
from screens.profile_screen import ProfileScreen
from screens.edit_profile_screen import EditProfileScreen
from screens.insights_screen import InsightsScreen
import theme


class AgriSenseApp(MDApp):
    current_user = None  # holds dict: user_id, first_name, email, user_type, ...

    def build(self):
        self.title = "AgriSense"
        self.theme_cls.primary_palette = theme.KIVYMD_THEME["primary_palette"]
        self.theme_cls.primary_hue = theme.KIVYMD_THEME["primary_hue"]
        self.theme_cls.theme_style = theme.KIVYMD_THEME["theme_style"]

        # Ensure DB tables exist + seed the 5 supported vegetables (FR: Crop data)
        init_db()

        sm = AgriSenseScreenManager()
        sm.app = self  # back-reference so screens can reach app.current_user

        sm.add_widget(LoginScreen())
        sm.add_widget(RegisterScreen())
        sm.add_widget(DashboardScreen())
        sm.add_widget(MarketScreen())
        sm.add_widget(ProfileScreen())
        sm.add_widget(EditProfileScreen())
        sm.add_widget(InsightsScreen())

        sm.current = "login"
        return sm


if __name__ == "__main__":
    AgriSenseApp().run()
