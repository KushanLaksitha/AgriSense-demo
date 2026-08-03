"""
AgriSense - Farmer Profile Screen
Displays the logged-in farmer's real profile data (name, email, user type,
registration date, preferred crops), account settings, and bottom navigation.
"""

from kivy.metrics import dp
from kivy.utils import get_color_from_hex
from kivy.uix.scrollview import ScrollView

from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel, MDIcon
from kivymd.uix.button import MDFlatButton, MDIconButton, MDRaisedButton
from kivymd.uix.card import MDCard
from kivymd.uix.dialog import MDDialog

from utils.toast import show_message
from theme import (
    BACKGROUND_LIGHT, PRIMARY, BACKGROUND_DARK, TEXT_DARK
)
from screens.dashboard_screen import NavItem



class SettingsRow(MDCard):
    """A single tappable settings row with icon, title and optional chevron."""
    def __init__(self, icon_name, title, is_danger=False, on_tap=None, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.size_hint_y = None
        self.height = dp(56)
        self.radius = [dp(10)]
        self.elevation = 0
        self.md_bg_color = get_color_from_hex("#FFFFFF")
        self.padding = (dp(16), dp(8))
        self.spacing = dp(12)
        self._on_tap = on_tap

        text_color = get_color_from_hex("#E53935") if is_danger else get_color_from_hex("#666666")
        title_color = get_color_from_hex("#E53935") if is_danger else get_color_from_hex(TEXT_DARK)

        icon = MDIcon(
            icon=icon_name,
            theme_text_color="Custom",
            text_color=text_color,
            font_size=dp(22),
            pos_hint={"center_y": 0.5}
        )
        title_lbl = MDLabel(
            text=title,
            bold=True,
            font_style="Body1",
            theme_text_color="Custom",
            text_color=title_color,
            pos_hint={"center_y": 0.5}
        )
        self.add_widget(icon)
        self.add_widget(title_lbl)

        if not is_danger:
            chevron = MDIcon(
                icon="chevron-right",
                theme_text_color="Custom",
                text_color=get_color_from_hex("#BBBBBB"),
                font_size=dp(20),
                size_hint_x=None,
                width=dp(24),
                pos_hint={"center_y": 0.5}
            )
            self.add_widget(chevron)

    def on_touch_up(self, touch):
        if self.collide_point(*touch.pos) and self._on_tap:
            self._on_tap()
        return super().on_touch_up(touch)


class ProfileScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "profile"
        self.md_bg_color = get_color_from_hex(BACKGROUND_LIGHT)

    def on_enter(self, *args):
        """Rebuild UI every time the screen is entered so it shows fresh user data."""
        self.clear_widgets()
        self._build_ui()

    def _get_user(self):
        """Return the current_user dict, or a placeholder if not logged in."""
        try:
            app = self.manager.app
            if app.current_user:
                return app.current_user
        except Exception:
            pass
        return {
            "first_name": "Farmer",
            "last_name": "",
            "email": "not-logged-in",
            "user_type": "Farmer",
            "created_at": None,
            "preferred_crops": "",
        }

    def _build_ui(self):
        user = self._get_user()
        full_name = f"{user['first_name']} {user['last_name']}".strip()
        user_type = user.get("user_type", "Farmer")
        email = user.get("email", "")
        created_at = user.get("created_at")
        preferred_crops_str = user.get("preferred_crops", "")

        # Format member-since date
        if created_at:
            try:
                member_since = created_at.strftime("%b %Y")
            except Exception:
                member_since = str(created_at)[:10]
        else:
            member_since = "N/A"

        # Parse preferred crops
        if preferred_crops_str:
            crop_list = [c.strip() for c in preferred_crops_str.split(",") if c.strip()]
        else:
            crop_list = []

        root = MDBoxLayout(
            orientation="vertical",
            md_bg_color=get_color_from_hex(BACKGROUND_LIGHT)
        )

        # ── Header ──────────────────────────────────────────────────────────
        header = MDBoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(56),
            padding=(dp(8), dp(4)),
            spacing=dp(0),
            md_bg_color=get_color_from_hex(BACKGROUND_LIGHT)
        )
        border_bottom = MDCard(
            size_hint_y=None, height=dp(1),
            md_bg_color=get_color_from_hex("#E2E8E2"), elevation=0
        )

        back_btn = MDIconButton(
            icon="arrow-left",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK),
            pos_hint={"center_y": 0.5}
        )
        back_btn.bind(on_release=lambda *x: self._go_back())

        title_lbl = MDLabel(
            text="Farmer Profile",
            bold=True,
            font_style="H6",
            halign="center",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK),
            pos_hint={"center_y": 0.5}
        )

        spacer = MDBoxLayout(size_hint_x=None, width=dp(48))

        header.add_widget(back_btn)
        header.add_widget(title_lbl)
        header.add_widget(spacer)
        root.add_widget(header)
        root.add_widget(border_bottom)

        # ── Scrollable Body ──────────────────────────────────────────────────
        scroll = ScrollView(do_scroll_x=False, do_scroll_y=True)
        scroll_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(0),
            padding=(dp(0), dp(0), dp(0), dp(80)),
            size_hint_y=None
        )
        scroll_layout.bind(minimum_height=scroll_layout.setter("height"))

        # ── Profile Hero ─────────────────────────────────────────────────────
        hero_outer = MDBoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(280),
            padding=(dp(24), dp(20)),
            spacing=dp(16)
        )

        avatar_col = MDBoxLayout(
            orientation="vertical",
            spacing=dp(8),
            size_hint_y=None,
            height=dp(196)
        )

        # Avatar - initials circle
        initials = ""
        if user["first_name"]:
            initials += user["first_name"][0].upper()
        if user.get("last_name"):
            initials += user["last_name"][0].upper()

        avatar_card = MDCard(
            size_hint=(None, None),
            size=(dp(120), dp(120)),
            radius=[dp(60)],
            elevation=3,
            line_color=get_color_from_hex(PRIMARY),
            line_width=3,
            md_bg_color=get_color_from_hex(PRIMARY),
            pos_hint={"center_x": 0.5}
        )
        avatar_lbl = MDLabel(
            text=initials,
            halign="center",
            valign="center",
            font_style="H3",
            bold=True,
            theme_text_color="Custom",
            text_color=get_color_from_hex(BACKGROUND_DARK)
        )
        avatar_card.add_widget(avatar_lbl)
        avatar_col.add_widget(avatar_card)

        # Name info block
        info_box = MDBoxLayout(
            orientation="vertical",
            spacing=dp(2),
            size_hint_y=None,
            height=dp(80)
        )
        name_lbl = MDLabel(
            text=full_name,
            bold=True,
            font_style="H5",
            halign="center",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK)
        )
        role_lbl = MDLabel(
            text=user_type,
            font_style="Subtitle1",
            halign="center",
            bold=True,
            theme_text_color="Custom",
            text_color=get_color_from_hex(PRIMARY)
        )
        since_lbl = MDLabel(
            text=f"Member since {member_since}",
            font_style="Caption",
            halign="center",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#666666")
        )
        info_box.add_widget(name_lbl)
        info_box.add_widget(role_lbl)
        info_box.add_widget(since_lbl)
        avatar_col.add_widget(info_box)
        hero_outer.add_widget(avatar_col)

        # Edit Profile button
        edit_btn = MDRaisedButton(
            text="Edit Profile",
            md_bg_color=get_color_from_hex(PRIMARY),
            theme_text_color="Custom",
            text_color=get_color_from_hex(BACKGROUND_DARK),
            font_size=dp(14),
            size_hint=(None, None),
            size=(dp(160), dp(40)),
            pos_hint={"center_x": 0.5},
            elevation=0
        )
        edit_btn.bind(on_release=lambda *x: self._go_edit_profile())
        hero_outer.add_widget(edit_btn)
        scroll_layout.add_widget(hero_outer)

        # ── Email Info Card ──────────────────────────────────────────────────
        email_section = MDBoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(100),
            padding=(dp(16), dp(8), dp(16), dp(8)),
            spacing=dp(10)
        )

        email_title = MDLabel(
            text="Contact",
            bold=True,
            font_style="H6",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK),
            size_hint_y=None,
            height=dp(28)
        )
        email_section.add_widget(email_title)

        email_card = MDCard(
            orientation="horizontal",
            radius=[dp(12)],
            elevation=0.5,
            md_bg_color=get_color_from_hex("#FFFFFF"),
            line_color=get_color_from_hex("#E2E8E2"),
            line_width=1,
            size_hint_y=None,
            height=dp(56),
            padding=(dp(12), dp(8)),
            spacing=dp(12)
        )
        email_icon_box = MDCard(
            size_hint=(None, None),
            size=(dp(40), dp(40)),
            radius=[dp(10)],
            elevation=0,
            md_bg_color=get_color_from_hex("#E8FBE6"),
            pos_hint={"center_y": 0.5}
        )
        email_icon = MDIcon(
            icon="email",
            theme_text_color="Custom",
            text_color=get_color_from_hex(PRIMARY),
            font_size=dp(20),
            pos_hint={"center_x": 0.5, "center_y": 0.5}
        )
        email_icon_box.add_widget(email_icon)
        email_card.add_widget(email_icon_box)

        email_lbl = MDLabel(
            text=email,
            font_style="Body1",
            bold=True,
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK),
            pos_hint={"center_y": 0.5}
        )
        email_card.add_widget(email_lbl)
        email_section.add_widget(email_card)
        scroll_layout.add_widget(email_section)


        # ── Account Settings ─────────────────────────────────────────────────
        settings_section = MDBoxLayout(
            orientation="vertical",
            size_hint_y=None,
            padding=(dp(16), dp(8), dp(16), dp(16)),
            spacing=dp(6)
        )
        settings_section.bind(minimum_height=settings_section.setter("height"))

        settings_title = MDLabel(
            text="Account Settings",
            bold=True,
            font_style="H6",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK),
            size_hint_y=None,
            height=dp(36)
        )
        settings_section.add_widget(settings_title)

        settings_section.add_widget(SettingsRow(
            icon_name="logout",
            title="Logout",
            is_danger=True,
            on_tap=self.confirm_logout
        ))
        scroll_layout.add_widget(settings_section)

        scroll.add_widget(scroll_layout)
        root.add_widget(scroll)

        # ── Bottom Navigation ────────────────────────────────────────────────
        nav_container = MDBoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(84),
            md_bg_color=get_color_from_hex("#FFFFFF")
        )
        border_line = MDCard(
            size_hint_y=None, height=dp(1),
            md_bg_color=get_color_from_hex("#E2E8E2"), elevation=0
        )
        nav_container.add_widget(border_line)

        nav_bar = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(52))
        nav_bar.add_widget(NavItem("Home", "home", False, PRIMARY, self.on_tab_clicked))
        nav_bar.add_widget(NavItem("Insights", "chart-line", False, PRIMARY, self.on_tab_clicked))
        nav_bar.add_widget(NavItem("Market", "storefront", False, PRIMARY, self.on_tab_clicked))
        nav_bar.add_widget(NavItem("Profile", "account", True, PRIMARY, self.on_tab_clicked))
        nav_container.add_widget(nav_bar)

        indicator_box = MDBoxLayout(size_hint_y=None, height=dp(20), padding=(0, dp(6)))
        indicator = MDCard(
            size_hint=(None, None),
            size=(dp(120), dp(4)),
            radius=[dp(2)],
            md_bg_color=get_color_from_hex(TEXT_DARK),
            elevation=0,
            pos_hint={"center_x": 0.5}
        )
        indicator_box.add_widget(indicator)
        nav_container.add_widget(indicator_box)

        root.add_widget(nav_container)
        self.add_widget(root)

    def _go_back(self):
        if self.manager:
            self.manager.current = "dashboard"

    def _go_edit_profile(self):
        if self.manager:
            self.manager.current = "edit_profile"


    def on_tab_clicked(self, tab_name):
        if tab_name == "Home":
            self.manager.current = "dashboard"
        elif tab_name == "Market":
            self.manager.current = "market"
        elif tab_name == "Insights":
            self.manager.current = "insights"
        elif tab_name == "Profile":
            pass  # already here
        else:
            show_message(f"Navigating to {tab_name}...")

    def confirm_logout(self):
        self.logout_dialog = MDDialog(
            title="Logout",
            text="Are you sure you want to log out?",
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    on_release=lambda *x: self.logout_dialog.dismiss()
                ),
                MDFlatButton(
                    text="LOGOUT",
                    theme_text_color="Custom",
                    text_color=get_color_from_hex("#E53935"),
                    on_release=lambda *x: self.perform_logout()
                )
            ]
        )
        self.logout_dialog.open()

    def perform_logout(self):
        if hasattr(self, "logout_dialog"):
            self.logout_dialog.dismiss()
        app = self.manager.app
        app.current_user = None
        self.manager.current = "login"
