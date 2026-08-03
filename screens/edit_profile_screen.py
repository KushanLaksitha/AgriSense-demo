"""
AgriSense - Edit Profile Screen
Allows the logged-in farmer to update their first name, last name, email,
and preferred crop selections, then save changes back to the database.
"""

from kivy.metrics import dp
from kivy.utils import get_color_from_hex
from kivy.uix.scrollview import ScrollView

from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel, MDIcon
from kivymd.uix.button import MDFlatButton, MDIconButton, MDRaisedButton
from kivymd.uix.card import MDCard
from kivymd.uix.textfield import MDTextField

from database.db_manager import get_session
from database.models import User, UserProfile
from utils.toast import show_message
from theme import (
    BACKGROUND_LIGHT, PRIMARY, BACKGROUND_DARK, TEXT_DARK, SUPPORTED_VEGETABLES
)


class CropCheckChip(MDCard):
    """A toggleable crop chip. Green when selected, grey outline when not."""
    def __init__(self, label_text, is_selected, primary_color, on_toggle=None, **kwargs):
        super().__init__(**kwargs)
        self.label_text = label_text
        self.is_selected = is_selected
        self.primary_color = primary_color
        self._on_toggle = on_toggle
        self.size_hint = (None, None)
        self.height = dp(38)
        self.width = dp(max(len(label_text) * 10 + 40, 88))
        self.radius = [dp(19)]
        self.elevation = 0
        self.padding = (dp(10), dp(4))
        self.spacing = dp(6)
        self.orientation = "horizontal"
        self._apply_style()

    def _apply_style(self):
        self.clear_widgets()
        if self.is_selected:
            self.md_bg_color = get_color_from_hex(self.primary_color)
            text_color = get_color_from_hex(BACKGROUND_DARK)
            self.line_color = get_color_from_hex(self.primary_color)
            icon = MDIcon(
                icon="check",
                theme_text_color="Custom",
                text_color=text_color,
                font_size=dp(16),
                pos_hint={"center_y": 0.5}
            )
            self.add_widget(icon)
        else:
            self.md_bg_color = get_color_from_hex("#FFFFFF")
            text_color = get_color_from_hex("#666666")
            self.line_color = get_color_from_hex("#CCCCCC")

        self.line_width = 1
        lbl = MDLabel(
            text=self.label_text,
            halign="center",
            valign="center",
            font_style="Caption",
            bold=True,
            theme_text_color="Custom",
            text_color=text_color,
            pos_hint={"center_y": 0.5}
        )
        self.add_widget(lbl)

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            touch.grab(self)
            return True
        return super().on_touch_down(touch)

    def on_touch_up(self, touch):
        if touch.grab_current is self:
            touch.ungrab(self)
            if self.collide_point(*touch.pos):
                self.is_selected = not self.is_selected
                self._apply_style()
                if self._on_toggle:
                    self._on_toggle(self.label_text, self.is_selected)
            return True
        return super().on_touch_up(touch)


class EditProfileScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "edit_profile"
        self.md_bg_color = get_color_from_hex(BACKGROUND_LIGHT)
        self.selected_crops = set()

    def on_enter(self, *args):
        """Rebuild UI with current user data every time we enter."""
        self.clear_widgets()
        self._build_ui()

    def _get_user(self):
        try:
            app = self.manager.app
            if app.current_user:
                return app.current_user
        except Exception:
            pass
        return {
            "user_id": None,
            "first_name": "",
            "last_name": "",
            "email": "",
            "user_type": "Farmer",
            "preferred_crops": "",
        }

    def _build_ui(self):
        user = self._get_user()
        preferred_crops_str = user.get("preferred_crops", "")
        if preferred_crops_str:
            self.selected_crops = set(
                c.strip() for c in preferred_crops_str.split(",") if c.strip()
            )
        else:
            self.selected_crops = set()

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
            text="Edit Profile",
            bold=True,
            font_style="H6",
            halign="center",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK),
            pos_hint={"center_y": 0.5}
        )

        # Spacer for right side to keep title centered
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
            padding=(dp(20), dp(24), dp(20), dp(40)),
            size_hint_y=None
        )
        scroll_layout.bind(minimum_height=scroll_layout.setter("height"))

        # ── Avatar Section (non-editable, just visual) ───────────────────────
        avatar_row = MDBoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(140),
            spacing=dp(8)
        )
        initials = ""
        if user["first_name"]:
            initials += user["first_name"][0].upper()
        if user.get("last_name"):
            initials += user["last_name"][0].upper()

        avatar_card = MDCard(
            size_hint=(None, None),
            size=(dp(96), dp(96)),
            radius=[dp(48)],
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
            font_style="H4",
            bold=True,
            theme_text_color="Custom",
            text_color=get_color_from_hex(BACKGROUND_DARK)
        )
        avatar_card.add_widget(avatar_lbl)
        avatar_row.add_widget(avatar_card)

        change_photo_lbl = MDLabel(
            text="Change Photo",
            halign="center",
            font_style="Caption",
            bold=True,
            theme_text_color="Custom",
            text_color=get_color_from_hex(PRIMARY),
            size_hint_y=None,
            height=dp(24)
        )
        avatar_row.add_widget(change_photo_lbl)
        scroll_layout.add_widget(avatar_row)

        # ── Form Fields ──────────────────────────────────────────────────────
        form_title = MDLabel(
            text="Personal Information",
            bold=True,
            font_style="Subtitle1",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK),
            size_hint_y=None,
            height=dp(28)
        )
        scroll_layout.add_widget(form_title)

        self.first_name_field = MDTextField(
            hint_text="First Name",
            text=user.get("first_name", ""),
            size_hint_y=None,
            height=dp(48),
            mode="rectangle",
        )
        scroll_layout.add_widget(self.first_name_field)

        self.last_name_field = MDTextField(
            hint_text="Last Name",
            text=user.get("last_name", ""),
            size_hint_y=None,
            height=dp(48),
            mode="rectangle",
        )
        scroll_layout.add_widget(self.last_name_field)

        self.email_field = MDTextField(
            hint_text="Email",
            text=user.get("email", ""),
            size_hint_y=None,
            height=dp(48),
            mode="rectangle",
        )
        scroll_layout.add_widget(self.email_field)

        # ── Crop Preferences ─────────────────────────────────────────────────
        crop_title = MDLabel(
            text="Preferred Crops",
            bold=True,
            font_style="Subtitle1",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK),
            size_hint_y=None,
            height=dp(28)
        )
        scroll_layout.add_widget(crop_title)

        crop_subtitle = MDLabel(
            text="Select the crops you cultivate",
            font_style="Caption",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#888888"),
            size_hint_y=None,
            height=dp(20)
        )
        scroll_layout.add_widget(crop_subtitle)

        # Crop chips grid (three spacious rows)
        chips_row1 = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(44), spacing=dp(10))
        chips_row2 = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(44), spacing=dp(10))
        chips_row3 = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(44), spacing=dp(10))

        for i, crop in enumerate(SUPPORTED_VEGETABLES):
            chip = CropCheckChip(
                label_text=crop,
                is_selected=(crop in self.selected_crops),
                primary_color=PRIMARY,
                on_toggle=self._on_crop_toggle
            )
            if i < 2:
                chips_row1.add_widget(chip)
            elif i < 4:
                chips_row2.add_widget(chip)
            else:
                chips_row3.add_widget(chip)

        scroll_layout.add_widget(chips_row1)
        scroll_layout.add_widget(chips_row2)
        scroll_layout.add_widget(chips_row3)

        # ── Save Button ──────────────────────────────────────────────────────
        spacer_box = MDBoxLayout(size_hint_y=None, height=dp(12))
        scroll_layout.add_widget(spacer_box)

        save_btn = MDRaisedButton(
            text="Save Changes",
            md_bg_color=get_color_from_hex(PRIMARY),
            theme_text_color="Custom",
            text_color=get_color_from_hex(BACKGROUND_DARK),
            font_size=dp(15),
            size_hint=(1, None),
            height=dp(48),
            pos_hint={"center_x": 0.5},
            elevation=0
        )
        save_btn.bind(on_release=lambda *x: self._save_profile())
        scroll_layout.add_widget(save_btn)

        # Cancel button
        cancel_btn = MDFlatButton(
            text="Cancel",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#666666"),
            font_size=dp(14),
            pos_hint={"center_x": 0.5}
        )
        cancel_btn.bind(on_release=lambda *x: self._go_back())
        scroll_layout.add_widget(cancel_btn)

        scroll.add_widget(scroll_layout)
        root.add_widget(scroll)
        self.add_widget(root)

    def _on_crop_toggle(self, crop_name, is_selected):
        if is_selected:
            self.selected_crops.add(crop_name)
        else:
            self.selected_crops.discard(crop_name)

    def _save_profile(self):
        user = self._get_user()
        user_id = user.get("user_id")
        if not user_id:
            show_message("No user logged in.")
            return

        first_name = self.first_name_field.text.strip()
        last_name = self.last_name_field.text.strip()
        email = self.email_field.text.strip().lower()

        if not first_name:
            show_message("First name is required.")
            return
        if not last_name:
            show_message("Last name is required.")
            return
        if not email or "@" not in email:
            show_message("Please enter a valid email.")
            return

        crops_str = ", ".join(sorted(self.selected_crops)) if self.selected_crops else ""

        session = get_session()
        try:
            db_user = session.query(User).filter(User.user_id == user_id).first()
            if not db_user:
                show_message("User not found in database.")
                return

            # Check email uniqueness if changed
            if email != db_user.email:
                existing = session.query(User).filter(
                    User.email == email,
                    User.user_id != user_id
                ).first()
                if existing:
                    show_message("This email is already used by another account.")
                    return

            db_user.first_name = first_name
            db_user.last_name = last_name
            db_user.email = email

            # Update preferred crops in profile
            profile = session.query(UserProfile).filter(
                UserProfile.user_id == user_id
            ).first()
            if profile:
                profile.preferred_crops = crops_str
            else:
                profile = UserProfile(
                    user_id=user_id,
                    preferred_crops=crops_str
                )
                session.add(profile)

            session.commit()

            # Update in-memory current_user
            app = self.manager.app
            app.current_user["first_name"] = first_name
            app.current_user["last_name"] = last_name
            app.current_user["email"] = email
            app.current_user["preferred_crops"] = crops_str

            show_message("Profile updated successfully!")
            self._go_back()
        except Exception as e:
            session.rollback()
            show_message(f"Error saving profile: {e}")
        finally:
            session.close()

    def _go_back(self):
        if self.manager:
            self.manager.current = "profile"
