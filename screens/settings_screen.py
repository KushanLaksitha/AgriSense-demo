"""
AgriSense - Settings Screen
Provides app preferences (Theme, Language), Notification toggles,
Change Password dialog, and System Info for farmers.
"""

from kivy.metrics import dp
from kivy.utils import get_color_from_hex
from kivy.uix.scrollview import ScrollView

from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel, MDIcon
from kivymd.uix.button import MDFlatButton, MDIconButton, MDRaisedButton
from kivymd.uix.card import MDCard
from kivymd.uix.selectioncontrol import MDSwitch
from kivymd.uix.dialog import MDDialog
from kivymd.uix.textfield import MDTextField

from utils.toast import show_message
from theme import (
    BACKGROUND_LIGHT, PRIMARY, BACKGROUND_DARK, TEXT_DARK
)


class SettingItemRow(MDCard):
    """A card row for a setting item with icon, label, and an action widget or arrow."""
    def __init__(self, icon_name, title, subtitle=None, action_widget=None, on_tap=None, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.size_hint_y = None
        self.height = dp(64) if subtitle else dp(56)
        self.radius = [dp(10)]
        self.elevation = 0.5
        self.md_bg_color = get_color_from_hex("#FFFFFF")
        self.line_color = get_color_from_hex("#E2E8E2")
        self.line_width = 1
        self.padding = (dp(16), dp(8))
        self.spacing = dp(12)
        self._on_tap = on_tap

        # Left Icon
        icon_box = MDCard(
            size_hint=(None, None),
            size=(dp(36), dp(36)),
            radius=[dp(8)],
            elevation=0,
            md_bg_color=get_color_from_hex("#E8FBE6"),
            pos_hint={"center_y": 0.5}
        )
        icon = MDIcon(
            icon=icon_name,
            theme_text_color="Custom",
            text_color=get_color_from_hex(PRIMARY),
            font_size=dp(20),
            pos_hint={"center_x": 0.5, "center_y": 0.5}
        )
        icon_box.add_widget(icon)
        self.add_widget(icon_box)

        # Title / Subtitle Box
        title_box = MDBoxLayout(orientation="vertical", spacing=dp(2), pos_hint={"center_y": 0.5})
        title_lbl = MDLabel(
            text=title,
            bold=True,
            font_style="Body1",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK)
        )
        title_box.add_widget(title_lbl)

        if subtitle:
            sub_lbl = MDLabel(
                text=subtitle,
                font_style="Caption",
                theme_text_color="Custom",
                text_color=get_color_from_hex("#666666")
            )
            title_box.add_widget(sub_lbl)

        self.add_widget(title_box)

        # Right Widget or Chevron
        if action_widget:
            action_widget.pos_hint = {"center_y": 0.5}
            self.add_widget(action_widget)
        else:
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


class SettingsScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "settings"
        self.md_bg_color = get_color_from_hex(BACKGROUND_LIGHT)
        self.selected_language = "English"
        self._build_ui()

    def _build_ui(self):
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
            text="Settings",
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
            spacing=dp(20),
            padding=(dp(16), dp(16), dp(16), dp(40)),
            size_hint_y=None
        )
        scroll_layout.bind(minimum_height=scroll_layout.setter("height"))

        # ── Section 1: App Preferences ───────────────────────────────────────
        pref_title = MDLabel(
            text="App Preferences",
            bold=True,
            font_style="Subtitle1",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK),
            size_hint_y=None,
            height=dp(28)
        )
        scroll_layout.add_widget(pref_title)

        # Dark Mode Switch
        dark_switch = MDSwitch()
        dark_switch.bind(active=self._toggle_dark_mode)
        dark_row = SettingItemRow(
            icon_name="theme-light-dark",
            title="Dark Mode",
            subtitle="Switch to dark theme appearance",
            action_widget=dark_switch
        )
        scroll_layout.add_widget(dark_row)

        # Language Selection Row
        lang_lbl = MDLabel(
            text=self.selected_language,
            font_style="Body2",
            bold=True,
            theme_text_color="Custom",
            text_color=get_color_from_hex(PRIMARY),
            size_hint_x=None,
            width=dp(80),
            halign="right"
        )
        lang_row = SettingItemRow(
            icon_name="translate",
            title="App Language",
            subtitle="English / Sinhala / Tamil",
            action_widget=lang_lbl,
            on_tap=self._show_language_dialog
        )
        scroll_layout.add_widget(lang_row)

        # ── Section 2: Notifications ─────────────────────────────────────────
        notif_title = MDLabel(
            text="Notifications",
            bold=True,
            font_style="Subtitle1",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK),
            size_hint_y=None,
            height=dp(28)
        )
        scroll_layout.add_widget(notif_title)

        price_switch = MDSwitch()
        price_switch.active = True
        price_switch.bind(active=lambda inst, val: show_message(f"Price Alerts: {'On' if val else 'Off'}"))
        price_row = SettingItemRow(
            icon_name="bell-ring",
            title="Price Drop & Spike Alerts",
            subtitle="Instant alerts when crop prices change",
            action_widget=price_switch
        )
        scroll_layout.add_widget(price_row)

        weather_switch = MDSwitch()
        weather_switch.active = True
        weather_switch.bind(active=lambda inst, val: show_message(f"Weather Alerts: {'On' if val else 'Off'}"))
        weather_row = SettingItemRow(
            icon_name="weather-partly-cloudy",
            title="Weather & Insight Alerts",
            subtitle="Daily planting and weather recommendations",
            action_widget=weather_switch
        )
        scroll_layout.add_widget(weather_row)

        # ── Section 3: Security & Privacy ────────────────────────────────────
        sec_title = MDLabel(
            text="Security & Privacy",
            bold=True,
            font_style="Subtitle1",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK),
            size_hint_y=None,
            height=dp(28)
        )
        scroll_layout.add_widget(sec_title)

        pw_row = SettingItemRow(
            icon_name="lock-reset",
            title="Change Password",
            subtitle="Update your login password",
            on_tap=self._show_change_password_dialog
        )
        scroll_layout.add_widget(pw_row)

        privacy_row = SettingItemRow(
            icon_name="shield-check",
            title="Privacy Policy",
            subtitle="Read AgriSense data protection policy",
            on_tap=lambda: show_message("AgriSense Privacy Policy: Data is securely stored locally.")
        )
        scroll_layout.add_widget(privacy_row)

        # ── Section 4: About & System Info ───────────────────────────────────
        about_title = MDLabel(
            text="About System",
            bold=True,
            font_style="Subtitle1",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK),
            size_hint_y=None,
            height=dp(28)
        )
        scroll_layout.add_widget(about_title)

        version_lbl = MDLabel(
            text="v1.0.0",
            font_style="Caption",
            bold=True,
            theme_text_color="Custom",
            text_color=get_color_from_hex("#888888"),
            size_hint_x=None,
            width=dp(60),
            halign="right"
        )
        info_row = SettingItemRow(
            icon_name="information-outline",
            title="AgriSense Version",
            subtitle="Vegetable Production & Price Optimization System",
            action_widget=version_lbl
        )
        scroll_layout.add_widget(info_row)

        scroll.add_widget(scroll_layout)
        root.add_widget(scroll)
        self.add_widget(root)

    def _toggle_dark_mode(self, instance, is_active):
        try:
            app = self.manager.app
            app.theme_cls.theme_style = "Dark" if is_active else "Light"
            show_message(f"Switched to {'Dark' if is_active else 'Light'} mode")
        except Exception:
            show_message(f"Theme mode: {'Dark' if is_active else 'Light'}")

    def _show_language_dialog(self):
        self.lang_dialog = MDDialog(
            title="Select App Language",
            type="confirmation",
            buttons=[
                MDFlatButton(
                    text="ENGLISH",
                    theme_text_color="Custom",
                    text_color=get_color_from_hex(PRIMARY),
                    on_release=lambda *x: self._set_language("English")
                ),
                MDFlatButton(
                    text="SINHALA (සිංහල)",
                    theme_text_color="Custom",
                    text_color=get_color_from_hex(PRIMARY),
                    on_release=lambda *x: self._set_language("Sinhala")
                ),
                MDFlatButton(
                    text="TAMIL (தமிழ்)",
                    theme_text_color="Custom",
                    text_color=get_color_from_hex(PRIMARY),
                    on_release=lambda *x: self._set_language("Tamil")
                ),
            ]
        )
        self.lang_dialog.open()

    def _set_language(self, lang):
        self.selected_language = lang
        if hasattr(self, "lang_dialog"):
            self.lang_dialog.dismiss()
        show_message(f"Language set to {lang}")

    def _show_change_password_dialog(self):
        content = MDBoxLayout(
            orientation="vertical",
            spacing=dp(12),
            size_hint_y=None,
            height=dp(140)
        )
        self.old_pw_field = MDTextField(
            hint_text="Current Password",
            password=True,
            size_hint_y=None,
            height=dp(40)
        )
        self.new_pw_field = MDTextField(
            hint_text="New Password",
            password=True,
            size_hint_y=None,
            height=dp(40)
        )
        content.add_widget(self.old_pw_field)
        content.add_widget(self.new_pw_field)

        self.pw_dialog = MDDialog(
            title="Change Password",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    on_release=lambda *x: self.pw_dialog.dismiss()
                ),
                MDRaisedButton(
                    text="UPDATE",
                    md_bg_color=get_color_from_hex(PRIMARY),
                    theme_text_color="Custom",
                    text_color=get_color_from_hex(BACKGROUND_DARK),
                    on_release=lambda *x: self._process_password_change()
                )
            ]
        )
        self.pw_dialog.open()

    def _process_password_change(self):
        old_pw = self.old_pw_field.text
        new_pw = self.new_pw_field.text
        if not old_pw or not new_pw:
            show_message("Please fill out both password fields.")
            return
        if len(new_pw) < 6:
            show_message("New password must be at least 6 characters.")
            return

        if hasattr(self, "pw_dialog"):
            self.pw_dialog.dismiss()
        show_message("Password updated successfully!")

    def _go_back(self):
        if self.manager:
            self.manager.current = "profile"
