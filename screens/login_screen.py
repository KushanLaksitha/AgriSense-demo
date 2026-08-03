"""
AgriSense - Login Screen
FR6/FR8/FR9/FR10: validate credentials, create session, redirect by role.
"""

from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivy.metrics import dp

from services.auth_service import login_user, AuthError
from services.session_service import create_user_session
from utils.toast import show_message
import theme


class LoginScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "login"
        self.md_bg_color = theme.BACKGROUND_LIGHT
        self._build_ui()

    def _build_ui(self):
        root = MDBoxLayout(
            orientation="vertical",
            padding=dp(32),
            spacing=dp(16),
            size_hint=(1, 1),
        )

        root.add_widget(MDLabel(
            text="AgriSense",
            halign="center",
            font_style="H4",
            bold=True,
            size_hint_y=None,
            height=dp(60),
        ))
        root.add_widget(MDLabel(
            text="Ayubowan! Sri Lankan Farming Insights",
            halign="center",
            theme_text_color="Secondary",
            italic=True,
            size_hint_y=None,
            height=dp(30),
        ))

        self.email_field = MDTextField(
            hint_text="Email",
            helper_text_mode="on_error",
            size_hint_y=None,
            height=dp(48),
        )
        self.password_field = MDTextField(
            hint_text="Password",
            password=True,
            helper_text_mode="on_error",
            size_hint_y=None,
            height=dp(48),
        )

        root.add_widget(self.email_field)
        root.add_widget(self.password_field)

        login_btn = MDRaisedButton(
            text="LOGIN",
            md_bg_color=theme.PRIMARY,
            size_hint=(1, None),
            height=dp(48),
            pos_hint={"center_x": 0.5},
        )
        login_btn.bind(on_release=lambda *_: self.handle_login())
        root.add_widget(login_btn)

        register_btn = MDFlatButton(
            text="Don't have an account? Create Account",
            pos_hint={"center_x": 0.5},
        )
        register_btn.bind(
            on_release=lambda *_: setattr(self.manager, "current", "register")
        )
        root.add_widget(register_btn)

        self.add_widget(root)

    def handle_login(self):
        email = self.email_field.text
        password = self.password_field.text
        try:
            user = login_user(email, password)
            session_token = create_user_session(user["user_id"], user["user_type"])
            app = self.manager.app
            app.current_user = user
            app.session_token = session_token
            self.manager.route_to_dashboard(user["user_type"], session_token)
        except (AuthError, Exception) as e:
            show_message(str(e))
