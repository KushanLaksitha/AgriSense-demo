"""
AgriSense - Role-Based Farmer Dashboard
FR10: Redirect to Role-Based Dashboard.
Provides a premium iOS-style mobile dashboard for farmers to see crops, quick actions,
season insights, weather, and access logout.
"""

from kivy.metrics import dp
from kivy.utils import get_color_from_hex
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.scrollview import ScrollView
from kivy.uix.relativelayout import RelativeLayout

from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel, MDIcon
from kivymd.uix.button import MDFlatButton
from kivymd.uix.card import MDCard
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.dialog import MDDialog
from kivymd.uix.fitimage import FitImage

from utils.toast import show_message
from theme import (
    BACKGROUND_LIGHT, PRIMARY, BACKGROUND_DARK, NEUTRAL_LIGHT, TEXT_LIGHT
)


class NavItem(ButtonBehavior, MDBoxLayout):
    def __init__(self, name, icon_name, is_active, primary_color, on_tab_select=None, **kwargs):
        super().__init__(**kwargs)
        self.name = name
        self.orientation = "vertical"
        self.spacing = dp(2)
        self.padding = (0, dp(4))
        self.align_items = "center"
        self.size_hint_x = 0.25
        self.on_tab_select = on_tab_select

        color = get_color_from_hex(primary_color) if is_active else get_color_from_hex("#9AA697")

        self.icon = MDIcon(
            icon=icon_name,
            theme_text_color="Custom",
            text_color=color,
            font_size=dp(24),
            pos_hint={"center_x": 0.5}
        )
        self.lbl = MDLabel(
            text=name,
            halign="center",
            font_style="Caption",
            bold=True,
            theme_text_color="Custom",
            text_color=color
        )
        self.add_widget(self.icon)
        self.add_widget(self.lbl)

    def on_release(self):
        if self.on_tab_select:
            self.on_tab_select(self.name)


class CropCard(MDCard):
    def __init__(self, name, health, status, image_url, primary_color, **kwargs):
        super().__init__(**kwargs)
        self.size_hint_y = None
        self.height = dp(88)
        self.radius = [dp(12)]
        self.elevation = 0.5
        self.padding = dp(12)
        self.spacing = dp(12)
        self.md_bg_color = get_color_from_hex("#FFFFFF")
        self.line_color = get_color_from_hex("#E2E8E2")
        self.line_width = 1

        # Left Image
        self.img = FitImage(
            source=image_url,
            size_hint=(None, None),
            size=(dp(64), dp(64)),
            radius=[dp(8)]
        )
        self.add_widget(self.img)

        # Info Box
        info = MDBoxLayout(orientation="vertical", spacing=dp(4))
        title_lbl = MDLabel(
            text=name,
            bold=True,
            font_style="Subtitle1",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#1B2417")
        )
        info.add_widget(title_lbl)

        health_box = MDBoxLayout(orientation="horizontal", spacing=dp(6), size_hint_y=None, height=dp(16))
        # Small circle icon for dot
        dot = MDIcon(
            icon="checkbox-blank-circle",
            theme_text_color="Custom",
            text_color=get_color_from_hex(primary_color),
            font_size=dp(8),
            size_hint=(None, None),
            size=(dp(8), dp(8)),
            pos_hint={"center_y": 0.5}
        )
        health_lbl = MDLabel(
            text=f"Health: {health}",
            font_style="Caption",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#2C3B28"),
            pos_hint={"center_y": 0.5}
        )
        health_box.add_widget(dot)
        health_box.add_widget(health_lbl)
        info.add_widget(health_box)
        self.add_widget(info)

        # Status Badge Container (Right aligned)
        badge_container = MDBoxLayout(
            size_hint=(None, 1),
            width=dp(80),
            padding=(0, dp(16)),
            pos_hint={"center_y": 0.5}
        )
        badge = MDCard(
            md_bg_color=get_color_from_hex("#E8FBE6"),
            radius=[dp(4)],
            elevation=0,
            size_hint=(1, None),
            height=dp(24)
        )
        badge_lbl = MDLabel(
            text=status,
            halign="center",
            valign="center",
            font_style="Caption",
            bold=True,
            theme_text_color="Custom",
            text_color=get_color_from_hex(primary_color)
        )
        badge.add_widget(badge_lbl)
        badge_container.add_widget(badge)
        self.add_widget(badge_container)


class ActionCard(MDCard):
    def __init__(self, title, icon_name, primary_color, on_action_select=None, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.padding = dp(12)
        self.spacing = dp(8)
        self.radius = [dp(12)]
        self.elevation = 0.5
        self.md_bg_color = get_color_from_hex("#FFFFFF")
        self.line_color = get_color_from_hex("#E2E8E2")
        self.line_width = 1
        self.size_hint_y = None
        self.height = dp(110)
        self.ripple_behavior = True
        self.on_action_select = on_action_select
        self.action_title = title.replace("\n", " ")

        # Circular Icon Box
        icon_bg = MDCard(
            size_hint=(None, None),
            size=(dp(44), dp(44)),
            radius=[dp(22)],
            md_bg_color=get_color_from_hex(primary_color),
            elevation=2,
            pos_hint={"center_x": 0.5}
        )
        icon = MDIcon(
            icon=icon_name,
            theme_text_color="Custom",
            text_color=get_color_from_hex("#FFFFFF"),
            font_size=dp(22),
            pos_hint={"center_x": 0.5, "center_y": 0.5}
        )
        icon_bg.add_widget(icon)
        self.add_widget(icon_bg)

        # Text Label
        lbl = MDLabel(
            text=title,
            halign="center",
            font_style="Caption",
            bold=True,
            theme_text_color="Custom",
            text_color=get_color_from_hex("#1B2417")
        )
        self.add_widget(lbl)

    def on_release(self):
        if self.on_action_select:
            self.on_action_select(self.action_title)


class InsightCard(MDCard):
    def __init__(self, primary_color, background_dark, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.padding = dp(16)
        self.spacing = dp(12)
        self.radius = [dp(16)]
        self.elevation = 1
        self.md_bg_color = get_color_from_hex(background_dark)
        self.size_hint_y = None
        self.height = dp(180)

        # Header row
        header_row = MDBoxLayout(orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(24))
        icon = MDIcon(
            icon="sprout",
            theme_text_color="Custom",
            text_color=get_color_from_hex(primary_color),
            font_size=dp(20),
            pos_hint={"center_y": 0.5}
        )
        title = MDLabel(
            text="Next Season Insight",
            bold=True,
            theme_text_color="Custom",
            text_color=get_color_from_hex("#FFFFFF"),
            pos_hint={"center_y": 0.5}
        )
        header_row.add_widget(icon)
        header_row.add_widget(title)
        self.add_widget(header_row)

        # Subtext
        subtext = MDLabel(
            text="Based on current soil conditions and weather forecasts for your region.",
            font_style="Caption",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#C5D3C2"),
            size_hint_y=None,
            height=dp(32)
        )
        self.add_widget(subtext)

        # Inner translucent card
        inner_card = MDCard(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(4),
            radius=[dp(8)],
            md_bg_color=get_color_from_hex("#2C3B28"),
            elevation=0
        )

        inner_header = MDBoxLayout(orientation="horizontal")
        inner_sub = MDLabel(
            text="OPTIMAL PLANTING TIME",
            font_style="Caption",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#8BC34A")
        )

        # High yield tag
        tag = MDCard(
            md_bg_color=get_color_from_hex(primary_color),
            radius=[dp(4)],
            elevation=0,
            size_hint=(None, None),
            size=(dp(70), dp(18))
        )
        tag_lbl = MDLabel(
            text="HIGH YIELD",
            halign="center",
            valign="center",
            font_style="Caption",
            bold=True,
            font_size=dp(8),
            theme_text_color="Custom",
            text_color=get_color_from_hex("#152210")
        )
        tag.add_widget(tag_lbl)

        inner_header.add_widget(inner_sub)
        inner_header.add_widget(tag)
        inner_card.add_widget(inner_header)

        crop_lbl = MDLabel(
            text="Carrots",
            bold=True,
            font_style="H6",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#FFFFFF")
        )
        date_lbl = MDLabel(
            text="Oct 15 - Oct 22",
            bold=True,
            theme_text_color="Custom",
            text_color=get_color_from_hex(primary_color)
        )
        inner_card.add_widget(crop_lbl)
        inner_card.add_widget(date_lbl)

        self.add_widget(inner_card)


class WeatherCard(MDCard):
    def __init__(self, primary_color, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.padding = dp(16)
        self.spacing = dp(12)
        self.radius = [dp(12)]
        self.elevation = 0
        self.md_bg_color = get_color_from_hex("#E8FBE6")
        self.line_color = get_color_from_hex("#C5D3C2")
        self.line_width = 1
        self.size_hint_y = None
        self.height = dp(72)
        self.align_items = "center"

        # Left: Sun icon and texts
        left_box = MDBoxLayout(orientation="horizontal", spacing=dp(10))
        sun_icon = MDIcon(
            icon="weather-sunny",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#FFC107"),
            font_size=dp(32),
            pos_hint={"center_y": 0.5}
        )
        left_box.add_widget(sun_icon)

        text_box = MDBoxLayout(orientation="vertical", spacing=dp(2), pos_hint={"center_y": 0.5})
        cond_lbl = MDLabel(
            text="Sunny Interval",
            bold=True,
            font_style="Body2",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#1B2417")
        )
        desc_lbl = MDLabel(
            text="Low humidity, good for spraying",
            font_style="Caption",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#666666")
        )
        text_box.add_widget(cond_lbl)
        text_box.add_widget(desc_lbl)
        left_box.add_widget(text_box)
        self.add_widget(left_box)

        # Right: Temp
        temp_box = MDBoxLayout(orientation="vertical", spacing=dp(2), size_hint=(None, 1), width=dp(60), pos_hint={"center_y": 0.5})
        temp_lbl = MDLabel(
            text="28°C",
            bold=True,
            font_style="Subtitle1",
            halign="right",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#1B2417")
        )
        today_lbl = MDLabel(
            text="TODAY",
            font_style="Caption",
            halign="right",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#666666")
        )
        temp_box.add_widget(temp_lbl)
        temp_box.add_widget(today_lbl)
        self.add_widget(temp_box)


class DashboardScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "dashboard"
        self.md_bg_color = get_color_from_hex(BACKGROUND_LIGHT)
        self._build_ui()

    def _build_ui(self):
        # Master root layout
        root = MDBoxLayout(orientation="vertical", md_bg_color=get_color_from_hex(BACKGROUND_LIGHT))

        # ------------------ Header Section ------------------
        header = MDBoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(80),
            padding=(dp(20), dp(10)),
            spacing=dp(10)
        )

        welcome_box = MDBoxLayout(orientation="vertical", spacing=dp(2))
        sub_welcome = MDLabel(
            text="WELCOME BACK",
            font_style="Caption",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#2C3B28"),
            bold=True
        )
        self.welcome_label = MDLabel(
            text="Hello, Farmer",
            font_style="H5",
            bold=True,
            theme_text_color="Custom",
            text_color=get_color_from_hex("#1B2417")
        )
        welcome_box.add_widget(sub_welcome)
        welcome_box.add_widget(self.welcome_label)
        header.add_widget(welcome_box)

        # Right Profile Photo with notification badge
        profile_container = MDBoxLayout(
            size_hint=(None, None),
            size=(dp(56), dp(56)),
            pos_hint={"center_y": 0.5}
        )

        rel = RelativeLayout(size_hint=(1, 1))

        profile_card = MDCard(
            size_hint=(None, None),
            size=(dp(48), dp(48)),
            radius=[dp(24)],
            elevation=0,
            pos_hint={"center_x": 0.5, "center_y": 0.5},
            ripple_behavior=True
        )
        # Bind click to confirmation logout
        profile_card.bind(on_release=lambda *x: self.confirm_logout())

        profile_img = FitImage(
            source="https://lh3.googleusercontent.com/aida-public/AB6AXuAyS-HIBzBqOX194kPSEFLky-YYqGzYaP-yPPUUwPsNM-lN10H6cAQdgvQ3pi0O-PJstCH9r8TMtyPZHNOWURGdjvpb2Yp4SpV4dxIIQvfBSp55TpUIJ4rOOwFRnb66w4hKoh9sMBQEg95uMRnjvHGAqk2mpW9Gedt84n0FG6eh3srR3j__PfRQWPCl6rie7sMRk4ngOdETx4uP4us6ScHg5U_MNOM7jeJeM9WEseQAczBAFkdkf8jYwIXNp0u-ASTBIc_s75lwvIF2",
            radius=[dp(24)]
        )
        profile_card.add_widget(profile_img)
        rel.add_widget(profile_card)

        # Red badge
        badge = MDCard(
            size_hint=(None, None),
            size=(dp(10), dp(10)),
            radius=[dp(5)],
            md_bg_color=get_color_from_hex("#FF3B30"),
            elevation=0,
            pos_hint={"top": 0.85, "right": 0.85}
        )
        rel.add_widget(badge)
        profile_container.add_widget(rel)
        header.add_widget(profile_container)
        root.add_widget(header)

        # ------------------ Scroll Body ------------------
        scroll = ScrollView(do_scroll_x=False, do_scroll_y=True)
        scroll_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(18),
            padding=(dp(20), dp(10), dp(20), dp(80)), # bottom padding leaves room for bottom nav
            size_hint_y=None
        )
        scroll_layout.bind(minimum_height=scroll_layout.setter("height"))

        # --- Section 1: My Crops ---
        my_crops_section = MDBoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
        my_crops_section.bind(minimum_height=my_crops_section.setter("height"))

        title_row = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(32))
        title_lbl = MDLabel(text="My Crops", bold=True, font_style="H6", theme_text_color="Custom", text_color=get_color_from_hex("#1B2417"))
        view_all_btn = MDFlatButton(
            text="View All",
            theme_text_color="Custom",
            text_color=get_color_from_hex(PRIMARY)
        )
        view_all_btn.bind(on_release=lambda *x: show_message("My Crops list is coming soon!"))
        title_row.add_widget(title_lbl)
        title_row.add_widget(view_all_btn)
        my_crops_section.add_widget(title_row)

        okra_card = CropCard(
            name="Okra",
            health="Excellent",
            status="GROWING",
            image_url="https://lh3.googleusercontent.com/aida-public/AB6AXuDsTIM0TRZrm0sSIX5tHATJ1k4ccOGdsSzJ_GmvBq-2eR9Id9JVMW_8DrZV3HyJXE3bJzpOS9Rb4LqAaAd4YivDgs2YVSVBANnchkm6_HhaaVsBxBlbLoukh59k9Ur9riMEg0dFsr92B0DORLKsBG1hkA9S3cih7saddNFcRzMB313ocJr2Nu9lLmAI4Jif-ELZ38HAqMtR7Q31NiAUagOaxL3sWzavzvzCOfOhrpiegdhXx0v1YpmGsvvNFnWzm-U-VSLRamM3n-2U",
            primary_color=PRIMARY
        )
        cabbage_card = CropCard(
            name="Cabbage",
            health="Good",
            status="GROWING",
            image_url="https://lh3.googleusercontent.com/aida-public/AB6AXuA5NOtG8igP_Taw7qlG8dEpbrC7ivA9ggkA9BBbAMHKjJqXLqwzYrIB88xu2u3nFXfznnP2I5q7nZYoPSBw0Z66CvNv2UN4b21FG7siMvFYl7BwPFFlx1tLHAUueAiar9Gsk55PhzVdEnNkjaFKtlgGgW6zo1XQeoXALfRCBTQmqrkgwcXTuEVveiJTIfxpk8pByaB-2KxGrc80ztVpUUJ_D8dOOQgwfBJCkuA5W3ZumggsOYgDe6C0tenLbJnQvycRhMzWg5jQBxkt",
            primary_color=PRIMARY
        )
        my_crops_section.add_widget(okra_card)
        my_crops_section.add_widget(cabbage_card)
        scroll_layout.add_widget(my_crops_section)

        # --- Section 2: Quick Actions ---
        quick_section = MDBoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
        quick_section.bind(minimum_height=quick_section.setter("height"))

        quick_lbl = MDLabel(text="Quick Actions", bold=True, font_style="Subtitle1", theme_text_color="Custom", text_color=get_color_from_hex("#1B2417"), size_hint_y=None, height=dp(32))
        quick_section.add_widget(quick_lbl)

        grid = MDGridLayout(cols=3, spacing=dp(12), size_hint_y=None, height=dp(110))
        check_health = ActionCard("Check\nHealth", "camera", PRIMARY, self.on_action_clicked)
        get_advice = ActionCard("Get\nAdvice", "forum", PRIMARY, self.on_action_clicked)
        market_prices = ActionCard("Market\nPrices", "trending-up", PRIMARY, self.on_action_clicked)
        grid.add_widget(check_health)
        grid.add_widget(get_advice)
        grid.add_widget(market_prices)
        quick_section.add_widget(grid)
        scroll_layout.add_widget(quick_section)

        # --- Section 3: Recommendation Insight ---
        insight_card = InsightCard(PRIMARY, BACKGROUND_DARK)
        scroll_layout.add_widget(insight_card)

        # --- Section 4: Weather Quick View ---
        weather_card = WeatherCard(PRIMARY)
        scroll_layout.add_widget(weather_card)

        scroll.add_widget(scroll_layout)
        root.add_widget(scroll)

        # ------------------ Bottom Navigation & Home Indicator ------------------
        nav_container = MDBoxLayout(orientation="vertical", size_hint_y=None, height=dp(84), md_bg_color=get_color_from_hex("#FFFFFF"))
        
        # Subtle top border line
        border_line = MDCard(size_hint_y=None, height=dp(1), md_bg_color=get_color_from_hex("#E2E8E2"), elevation=0)
        nav_container.add_widget(border_line)

        nav_bar = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(52))
        
        tab_home = NavItem("Home", "home", True, PRIMARY, self.on_tab_clicked)
        tab_insights = NavItem("Insights", "chart-line", False, PRIMARY, self.on_tab_clicked)
        tab_market = NavItem("Market", "storefront", False, PRIMARY, self.on_tab_clicked)
        tab_profile = NavItem("Profile", "account", False, PRIMARY, self.on_tab_clicked)
        
        nav_bar.add_widget(tab_home)
        nav_bar.add_widget(tab_insights)
        nav_bar.add_widget(tab_market)
        nav_bar.add_widget(tab_profile)
        nav_container.add_widget(nav_bar)

        # simulated iOS Home Indicator
        indicator_box = MDBoxLayout(size_hint_y=None, height=dp(20), padding=(0, dp(6)))
        indicator = MDCard(
            size_hint=(None, None),
            size=(dp(120), dp(4)),
            radius=[dp(2)],
            md_bg_color=get_color_from_hex("#1B2417"),
            elevation=0,
            pos_hint={"center_x": 0.5}
        )
        indicator_box.add_widget(indicator)
        nav_container.add_widget(indicator_box)

        root.add_widget(nav_container)
        self.add_widget(root)

    def on_pre_enter(self, *args):
        app = self.manager.app
        user = getattr(app, "current_user", None)
        if user:
            self.welcome_label.text = f"Hello, {user['first_name']}"

    def on_action_clicked(self, action_title):
        if "Market" in action_title:
            self.manager.current = "market"
        else:
            show_message(f"Action '{action_title}' triggered!")

    def on_tab_clicked(self, tab_name):
        if tab_name == "Profile":
            self.manager.current = "profile"
        elif tab_name == "Market":
            self.manager.current = "market"
        elif tab_name == "Insights":
            self.manager.current = "insights"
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
                    text_color=get_color_from_hex("#FF3B30"),
                    on_release=lambda *x: self.perform_logout()
                )
            ]
        )
        self.logout_dialog.open()

    def perform_logout(self):
        if hasattr(self, "logout_dialog"):
            self.logout_dialog.dismiss()
        self.logout()

    def logout(self):
        app = self.manager.app
        app.current_user = None
        self.manager.current = "login"
