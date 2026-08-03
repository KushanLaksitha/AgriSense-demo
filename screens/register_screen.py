"""
AgriSense - Register Screen
FR1: Validate Registration Input, FR3: Create User Account
"""

from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.dialog import MDDialog
from kivymd.uix.list import OneLineAvatarIconListItem, IRightBodyTouch
from kivymd.uix.selectioncontrol import MDCheckbox
from kivy.metrics import dp
from kivy.uix.scrollview import ScrollView

from services.auth_service import register_user, AuthError
from utils.toast import show_message
from theme import (
    USER_ROLES, SRI_LANKA_DISTRICTS, SUPPORTED_VEGETABLES,
    PRIMARY, BACKGROUND_LIGHT,
)


class CropCheckbox(MDCheckbox, IRightBodyTouch):
    pass


class CropListItem(OneLineAvatarIconListItem):
    def __init__(self, text, active=False, **kwargs):
        super().__init__(**kwargs)
        self.text = text
        self.checkbox = CropCheckbox(active=active)
        self.add_widget(self.checkbox)

    def on_release(self):
        self.checkbox.active = not self.checkbox.active


class RegisterScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "register"
        self.md_bg_color = BACKGROUND_LIGHT
        self.selected_user_type = None
        self.selected_district = None
        self.selected_crops = []

        # Keep a reference to whichever dropdown menu is currently open so
        # it can be closed as soon as the user picks an item.
        self._active_menu = None

        self._build_ui()

    def _build_ui(self):
        scroll = ScrollView()
        form = MDBoxLayout(
            orientation="vertical",
            padding=dp(32),
            spacing=dp(12),
            size_hint_y=None,
        )
        form.bind(minimum_height=form.setter("height"))

        form.add_widget(MDLabel(
            text="Create Account", halign="center", font_style="H5",
            bold=True, size_hint_y=None, height=dp(48),
        ))

        self.first_name = MDTextField(hint_text="First Name", size_hint_y=None, height=dp(48))
        self.last_name = MDTextField(hint_text="Last Name", size_hint_y=None, height=dp(48))
        self.email = MDTextField(hint_text="Email", size_hint_y=None, height=dp(48))
        self.password = MDTextField(hint_text="Password", password=True, size_hint_y=None, height=dp(48))
        self.confirm_password = MDTextField(hint_text="Confirm Password", password=True, size_hint_y=None, height=dp(48))

        self.user_type_btn = MDFlatButton(
            text="Select User Type", size_hint_y=None, height=dp(48)
        )
        self.user_type_btn.bind(on_release=self.open_user_type_menu)

        self.district_btn = MDFlatButton(
            text="Select District/Region", size_hint_y=None, height=dp(48)
        )
        self.district_btn.bind(on_release=self.open_district_menu)

        self.crop_btn = MDFlatButton(
            text="Select Preferred Crops", size_hint_y=None, height=dp(48)
        )
        self.crop_btn.bind(on_release=self.open_crop_menu)

        for widget in [
            self.first_name, self.last_name, self.email,
            self.user_type_btn, self.district_btn, self.crop_btn,
            self.password, self.confirm_password,
        ]:
            form.add_widget(widget)

        submit_btn = MDRaisedButton(
            text="REGISTER", md_bg_color=PRIMARY,
            size_hint=(1, None), height=dp(48), pos_hint={"center_x": 0.5},
        )
        submit_btn.bind(on_release=lambda *_: self.handle_register())
        form.add_widget(submit_btn)

        back_btn = MDFlatButton(
            text="Already have an account? Login",
            pos_hint={"center_x": 0.5},
        )
        back_btn.bind(on_release=lambda *_: setattr(self.manager, "current", "login"))
        form.add_widget(back_btn)

        scroll.add_widget(form)
        self.add_widget(scroll)

    # ---------------------------------------------------------------
    # Generic dropdown helper - every menu opened through here closes
    # itself the moment an item is selected.
    # ---------------------------------------------------------------
    def _open_menu(self, caller, options, on_select, max_height=None):
        # Close any menu that might still be open
        if self._active_menu:
            self._active_menu.dismiss()
            self._active_menu = None

        def _select(value):
            on_select(value)
            if self._active_menu:
                self._active_menu.dismiss()
                self._active_menu = None

        items = [
            {"text": option, "on_release": lambda x=option: _select(x)}
            for option in options
        ]
        menu_kwargs = {"caller": caller, "items": items, "width_mult": 3}
        if max_height:
            menu_kwargs["max_height"] = max_height

        self._active_menu = MDDropdownMenu(**menu_kwargs)
        self._active_menu.open()

    def open_user_type_menu(self, instance):
        self._open_menu(instance, USER_ROLES, self.set_user_type)

    def set_user_type(self, role):
        self.selected_user_type = role
        self.user_type_btn.text = role

    def open_district_menu(self, instance):
        self._open_menu(
            instance, SRI_LANKA_DISTRICTS, self.set_district, max_height=dp(300)
        )

    def set_district(self, district):
        self.selected_district = district
        self.district_btn.text = district

    def open_crop_menu(self, instance):
        # Dynamically build checkbox list items based on self.selected_crops
        self.crop_dialog_items = [
            CropListItem(
                text=crop,
                active=(crop in self.selected_crops)
            )
            for crop in SUPPORTED_VEGETABLES
        ]

        self.crop_dialog = MDDialog(
            title="Select Preferred Crops",
            type="confirmation",
            items=self.crop_dialog_items,
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    theme_text_color="Custom",
                    text_color=self.theme_cls.primary_color,
                    on_release=lambda *x: self.crop_dialog.dismiss(),
                ),
                MDFlatButton(
                    text="OK",
                    theme_text_color="Custom",
                    text_color=self.theme_cls.primary_color,
                    on_release=lambda *x: self.save_crop_selection(),
                ),
            ],
        )
        self.crop_dialog.open()

    def save_crop_selection(self):
        self.selected_crops = [
            item.text for item in self.crop_dialog_items if item.checkbox.active
        ]
        if self.selected_crops:
            self.crop_btn.text = ", ".join(self.selected_crops)
        else:
            self.crop_btn.text = "Select Preferred Crops"
        self.crop_dialog.dismiss()

    def handle_register(self):
        try:
            preferred_crops_str = ",".join(self.selected_crops) if self.selected_crops else None
            register_user(
                self.first_name.text,
                self.last_name.text,
                self.email.text,
                self.selected_user_type,
                self.selected_district,
                self.password.text,
                self.confirm_password.text,
                preferred_crop=preferred_crops_str,
            )
            show_message("Account created! Please login.")
            self.manager.current = "login"
        except AuthError as e:
            show_message(str(e))
