"""
AgriSense - Market Prices Screen (Redesigned)
Provides a premium dashboard layout for viewing regional comparisons,
search options, daily trends with mini graphs, and nearby economic centers.
"""

from kivy.metrics import dp
from kivy.utils import get_color_from_hex
from kivy.uix.scrollview import ScrollView
from kivy.uix.relativelayout import RelativeLayout
from kivy.uix.textinput import TextInput

from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel, MDIcon
from kivymd.uix.button import MDFlatButton, MDIconButton, MDRaisedButton
from kivymd.uix.card import MDCard
from kivymd.uix.dialog import MDDialog
from kivymd.uix.fitimage import FitImage

from utils.toast import show_message
from theme import (
    BACKGROUND_LIGHT, PRIMARY, BACKGROUND_DARK, NEUTRAL_LIGHT, TEXT_LIGHT
)
from screens.dashboard_screen import NavItem



class RegionalComparisonRow(MDBoxLayout):
    def __init__(self, crop_name, avg_price, matale_price, kandy_price, primary_color, border_highlight=False, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.spacing = dp(8)
        self.size_hint_y = None
        self.height = dp(88)

        # Crop header row
        hdr = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(24))
        name_lbl = MDLabel(
            text=crop_name,
            bold=True,
            font_style="Body1",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#1B2417")
        )
        price_lbl = MDLabel(
            text=f"Rs. {avg_price}",
            bold=True,
            halign="right",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#FF3B30") if border_highlight else get_color_from_hex(primary_color)
        )
        hdr.add_widget(name_lbl)
        hdr.add_widget(price_lbl)
        self.add_widget(hdr)

        # Comparison row (Matale vs Kandy)
        comp_row = MDBoxLayout(orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(48))

        # Matale Box
        matale_box = self.create_price_box("Matale", matale_price, primary_color if border_highlight else None)
        # Kandy Box
        kandy_box = self.create_price_box("Kandy", kandy_price, "#FF3B30" if border_highlight else None)

        comp_row.add_widget(matale_box)
        comp_row.add_widget(kandy_box)
        self.add_widget(comp_row)

    def create_price_box(self, location, price, border_color_hex=None):
        container = MDCard(
            orientation="horizontal",
            radius=[dp(8)],
            elevation=0,
            md_bg_color=get_color_from_hex("#F1F5F0")
        )

        if border_color_hex:
            accent_bar = MDCard(
                size_hint=(None, 1),
                width=dp(3),
                radius=[dp(2), 0, 0, dp(2)],
                md_bg_color=get_color_from_hex(border_color_hex),
                elevation=0
            )
            container.add_widget(accent_bar)

        content = MDBoxLayout(
            orientation="horizontal",
            padding=(dp(8), dp(4)),
            spacing=dp(4)
        )
        loc_lbl = MDLabel(
            text=location,
            font_style="Caption",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#666666"),
            pos_hint={"center_y": 0.5}
        )
        price_lbl = MDLabel(
            text=f"Rs. {price}",
            bold=True,
            halign="right",
            font_style="Body2",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#1B2417"),
            pos_hint={"center_y": 0.5}
        )

        content.add_widget(loc_lbl)
        content.add_widget(price_lbl)
        container.add_widget(content)
        return container


class DailyTrendCard(MDCard):
    def __init__(self, crop_name, avg_price, trend_val, trend_dir, bar_heights, primary_color, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.padding = dp(16)
        self.spacing = dp(12)
        self.radius = [dp(12)]
        self.elevation = 0.5
        self.md_bg_color = get_color_from_hex("#FFFFFF")
        self.line_color = get_color_from_hex("#E2E8E2")
        self.line_width = 1
        self.size_hint_y = None
        self.height = dp(164)

        # Info row (Header)
        hdr = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(40))
        left_box = MDBoxLayout(orientation="vertical", spacing=dp(2))
        avg_lbl = MDLabel(
            text="Average Price",
            font_style="Caption",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#666666")
        )
        name_lbl = MDLabel(
            text=crop_name,
            bold=True,
            font_style="Body1",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#1B2417")
        )
        left_box.add_widget(avg_lbl)
        left_box.add_widget(name_lbl)
        hdr.add_widget(left_box)

        right_box = MDBoxLayout(orientation="vertical", spacing=dp(2), size_hint_x=None, width=dp(100))

        if trend_dir == "up":
            t_icon = "trending-up"
            t_color = primary_color
            t_text = f"+{trend_val}%"
        elif trend_dir == "down":
            t_icon = "trending-down"
            t_color = "#f44336"
            t_text = f"-{trend_val}%"
        else:
            t_icon = "minus"
            t_color = "#9e9e9e"
            t_text = "0%"

        price_lbl = MDLabel(
            text=f"Rs. {avg_price}",
            bold=True,
            font_style="Body1",
            halign="right",
            theme_text_color="Custom",
            text_color=get_color_from_hex(t_color)
        )

        trend_row = MDBoxLayout(orientation="horizontal", spacing=dp(2), size_hint_y=None, height=dp(16), pos_hint={"right": 1})
        icon = MDIcon(
            icon=t_icon,
            theme_text_color="Custom",
            text_color=get_color_from_hex(t_color),
            font_size=dp(14),
            size_hint=(None, None),
            size=(dp(14), dp(14)),
            pos_hint={"center_y": 0.5}
        )
        trend_lbl = MDLabel(
            text=t_text,
            font_style="Caption",
            bold=True,
            theme_text_color="Custom",
            text_color=get_color_from_hex(t_color),
            pos_hint={"center_y": 0.5},
            halign="right"
        )
        trend_row.add_widget(icon)
        trend_row.add_widget(trend_lbl)

        right_box.add_widget(price_lbl)
        right_box.add_widget(trend_row)
        hdr.add_widget(right_box)
        self.add_widget(hdr)

        # Bar Chart Row
        chart_row = MDBoxLayout(
            orientation="horizontal",
            spacing=dp(6),
            size_hint_y=None,
            height=dp(64),
            padding=(0, dp(4))
        )

        for idx, h_ratio in enumerate(bar_heights):
            is_last = (idx == len(bar_heights) - 1)
            if is_last:
                bar_color = get_color_from_hex(primary_color)
            else:
                c = get_color_from_hex(primary_color)
                bar_color = [c[0], c[1], c[2], 0.2]

            bar_container = MDBoxLayout(size_hint=(0.14, 1))
            bar = MDCard(
                size_hint=(1, h_ratio),
                md_bg_color=bar_color,
                radius=[dp(2), dp(2), 0, 0],
                elevation=0,
                pos_hint={"bottom": 1}
            )
            bar_container.add_widget(bar)
            chart_row.add_widget(bar_container)

        self.add_widget(chart_row)


class MarketScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "market"
        self.md_bg_color = get_color_from_hex(BACKGROUND_LIGHT)
        self._build_ui()

    def _build_ui(self):
        root = MDBoxLayout(orientation="vertical", md_bg_color=get_color_from_hex(BACKGROUND_LIGHT))

        # ------------------ Header Section ------------------
        header = MDBoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(56),
            padding=(dp(16), dp(4)),
            spacing=dp(10)
        )
        border_bottom = MDCard(size_hint_y=None, height=dp(1), md_bg_color=get_color_from_hex("#E2E8E2"), elevation=0)

        left_header = MDBoxLayout(orientation="horizontal", spacing=dp(8), pos_hint={"center_y": 0.5})
        store_icon = MDIcon(
            icon="storefront",
            theme_text_color="Custom",
            text_color=get_color_from_hex(PRIMARY),
            font_size=dp(24),
            pos_hint={"center_y": 0.5}
        )
        title_lbl = MDLabel(
            text="Market Prices",
            bold=True,
            font_style="H6",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#1B2417"),
            pos_hint={"center_y": 0.5}
        )
        left_header.add_widget(store_icon)
        left_header.add_widget(title_lbl)
        header.add_widget(left_header)

        bell_btn = MDIconButton(
            icon="bell",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#1B2417"),
            pos_hint={"center_y": 0.5}
        )
        bell_btn.bind(on_release=lambda *x: show_message("Notifications coming soon!"))
        header.add_widget(bell_btn)

        root.add_widget(header)
        root.add_widget(border_bottom)

        # ------------------ Search (Sticky) ------------------
        sticky_box = MDBoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(68),
            padding=(dp(16), dp(10)),
            spacing=dp(0),
            md_bg_color=get_color_from_hex(BACKGROUND_LIGHT)
        )

        search_bar = MDCard(
            orientation="horizontal",
            padding=(dp(12), dp(2)),
            spacing=dp(8),
            radius=[dp(12)],
            md_bg_color=get_color_from_hex("#FFFFFF"),
            line_color=get_color_from_hex("#E2E8E2"),
            line_width=1,
            size_hint_y=None,
            height=dp(48)
        )
        search_icon = MDIcon(
            icon="magnify",
            theme_text_color="Custom",
            text_color=get_color_from_hex(PRIMARY),
            font_size=dp(20),
            pos_hint={"center_y": 0.5}
        )
        search_input = TextInput(
            hint_text="Search vegetables or markets...",
            background_color=[0, 0, 0, 0],
            foreground_color=get_color_from_hex("#1B2417"),
            multiline=False,
            font_size=dp(14),
            padding=(dp(2), dp(12))
        )
        search_bar.add_widget(search_icon)
        search_bar.add_widget(search_input)
        sticky_box.add_widget(search_bar)

        root.add_widget(sticky_box)

        # ------------------ Scroll Body ------------------
        scroll = ScrollView(do_scroll_x=False, do_scroll_y=True)
        scroll_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(18),
            padding=(dp(16), dp(8), dp(16), dp(80)),
            size_hint_y=None
        )
        scroll_layout.bind(minimum_height=scroll_layout.setter("height"))

        # --- Section 1: Regional Comparison ---
        comparison_card = MDCard(
            orientation="vertical",
            padding=dp(16),
            spacing=dp(12),
            radius=[dp(12)],
            elevation=0.5,
            md_bg_color=get_color_from_hex("#FFFFFF"),
            line_color=get_color_from_hex("#E2E8E2"),
            line_width=1,
            size_hint_y=None
        )
        comparison_card.bind(minimum_height=comparison_card.setter("height"))

        comp_hdr = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(28))
        comp_title = MDLabel(
            text="Regional Comparison: Matale vs Kandy",
            bold=True,
            font_style="Subtitle2",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#666666")
        )
        badge = MDCard(
            md_bg_color=get_color_from_hex("#E8FBE6"),
            radius=[dp(12)],
            elevation=0,
            size_hint=(None, None),
            size=(dp(90), dp(20)),
            pos_hint={"center_y": 0.5}
        )
        badge_lbl = MDLabel(
            text="LIVE UPDATES",
            halign="center",
            valign="center",
            font_style="Caption",
            bold=True,
            font_size=dp(8),
            theme_text_color="Custom",
            text_color=get_color_from_hex(PRIMARY)
        )
        badge.add_widget(badge_lbl)
        comp_hdr.add_widget(comp_title)
        comp_hdr.add_widget(badge)
        comparison_card.add_widget(comp_hdr)

        okra_row = RegionalComparisonRow("Okra (Bandakka)", "180.00", "165", "195", PRIMARY, False)
        cabbage_row = RegionalComparisonRow("Cabbage (Gowa)", "240.00", "210", "270", PRIMARY, True)
        comparison_card.add_widget(okra_row)
        comparison_card.add_widget(cabbage_row)
        scroll_layout.add_widget(comparison_card)

        # --- Section 2: Daily Price Trends ---
        trends_lbl = MDLabel(
            text="Daily Price Trends",
            bold=True,
            font_style="H6",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#1B2417"),
            size_hint_y=None,
            height=dp(32)
        )
        scroll_layout.add_widget(trends_lbl)

        beans_card = DailyTrendCard(
            crop_name="Beans (Bonchi)",
            avg_price="320.00",
            trend_val="12",
            trend_dir="up",
            bar_heights=[0.66, 0.5, 0.75, 0.66, 0.8, 0.83, 1.0],
            primary_color=PRIMARY
        )
        carrots_card = DailyTrendCard(
            crop_name="Carrots (Carat)",
            avg_price="280.00",
            trend_val="4",
            trend_dir="down",
            bar_heights=[1.0, 0.8, 0.83, 0.66, 0.75, 0.66, 0.5],
            primary_color=PRIMARY
        )
        leeks_card = DailyTrendCard(
            crop_name="Leeks",
            avg_price="190.00",
            trend_val="0",
            trend_dir="same",
            bar_heights=[0.66, 0.66, 0.66, 0.66, 0.66, 0.66, 0.66],
            primary_color=PRIMARY
        )
        scroll_layout.add_widget(beans_card)
        scroll_layout.add_widget(carrots_card)
        scroll_layout.add_widget(leeks_card)

        # --- Section 3: economic centers Map Preview ---
        map_title = MDLabel(
            text="Nearby Economic Centers",
            bold=True,
            font_style="H6",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#1B2417"),
            size_hint_y=None,
            height=dp(32)
        )
        scroll_layout.add_widget(map_title)

        map_card = MDCard(
            radius=[dp(12)],
            elevation=1,
            size_hint_y=None,
            height=dp(180)
        )

        map_rel = RelativeLayout(size_hint=(1, 1))

        map_img = FitImage(
            source="https://lh3.googleusercontent.com/aida-public/AB6AXuDkrL_Xq1deMXiNcKg2izy_qtQzo4J4jqIAcZdrN5rcokayyz98GLl-jvvlWi8MOPNsrOZQ2xIf588kJ6yCltdzt10s-bfaWh6lL4vJfNkqYSCjZ9oIjaBncR1sVsKDTQpTxLPXVeKQYI4NIK1mQTGYcU6fYz3vtEp_OkRoyCU0rX3ocjZfVpcPs43tvuugJYJ3B2jPpFI8uHV2ZfS8E_IYtoamY5SuJ9FUJvcKMMSbDtlHdkPrNYqMCxCDAhXs2BtrQ3y2ylHG4sDV",
            radius=[dp(12)]
        )
        map_rel.add_widget(map_img)

        # Dark overlay
        overlay = MDCard(
            md_bg_color=[0, 0, 0, 0.25],
            radius=[dp(12)],
            elevation=0
        )
        map_rel.add_widget(overlay)

        # Center button overlay
        overlay_btn = MDCard(
            orientation="horizontal",
            radius=[dp(24)],
            elevation=0,
            md_bg_color=get_color_from_hex("#FFFFFFFA"),
            size_hint=(None, None),
            size=(dp(220), dp(44)),
            pos_hint={"center_x": 0.5, "center_y": 0.5},
            padding=(dp(12), dp(4)),
            spacing=dp(6)
        )
        loc_icon = MDIcon(
            icon="map-marker",
            theme_text_color="Custom",
            text_color=get_color_from_hex(PRIMARY),
            font_size=dp(18),
            pos_hint={"center_y": 0.5}
        )
        overlay_lbl = MDLabel(
            text="View 12 Centers Near You",
            bold=True,
            font_style="Caption",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#1B2417"),
            pos_hint={"center_y": 0.5}
        )
        overlay_btn.add_widget(loc_icon)
        overlay_btn.add_widget(overlay_lbl)
        map_rel.add_widget(overlay_btn)

        map_card.add_widget(map_rel)
        scroll_layout.add_widget(map_card)

        scroll.add_widget(scroll_layout)
        root.add_widget(scroll)

        # ------------------ Bottom Navigation & Home Indicator ------------------
        nav_container = MDBoxLayout(orientation="vertical", size_hint_y=None, height=dp(84), md_bg_color=get_color_from_hex("#FFFFFF"))
        border_line = MDCard(size_hint_y=None, height=dp(1), md_bg_color=get_color_from_hex("#E2E8E2"), elevation=0)
        nav_container.add_widget(border_line)

        nav_bar = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(52))
        tab_home = NavItem("Home", "home", False, PRIMARY, self.on_tab_clicked)
        tab_insights = NavItem("Insights", "chart-line", False, PRIMARY, self.on_tab_clicked)
        tab_market = NavItem("Market", "storefront", True, PRIMARY, self.on_tab_clicked)
        tab_profile = NavItem("Profile", "account", False, PRIMARY, self.on_tab_clicked)

        nav_bar.add_widget(tab_home)
        nav_bar.add_widget(tab_insights)
        nav_bar.add_widget(tab_market)
        nav_bar.add_widget(tab_profile)
        nav_container.add_widget(nav_bar)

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


    def on_tab_clicked(self, tab_name):
        if tab_name == "Home":
            self.manager.current = "dashboard"
        elif tab_name == "Profile":
            self.manager.current = "profile"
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
