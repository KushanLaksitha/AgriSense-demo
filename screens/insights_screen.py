"""
AgriSense - Market Insights Screen (Interactive Vegetable Forecasts)
Provides 30-Day price trend forecasts with native vector graph visualization,
dynamic crop filter chips (Okra, Beans, Cabbage, Leeks, Carrots), market movers analysis,
and predictive market tips.
"""

from kivy.metrics import dp
from kivy.utils import get_color_from_hex
from kivy.uix.scrollview import ScrollView
from kivy.uix.relativelayout import RelativeLayout
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.graphics import Color, Line, SmoothLine

from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel, MDIcon
from kivymd.uix.button import MDFlatButton, MDIconButton
from kivymd.uix.card import MDCard
from kivymd.uix.dialog import MDDialog

from utils.toast import show_message
from theme import (
    BACKGROUND_LIGHT, PRIMARY, BACKGROUND_DARK, TEXT_DARK, NEUTRAL_LIGHT
)
from screens.dashboard_screen import NavItem


# ── Dynamic Forecast Graph Data ──────────────────────────────────────────────
CROP_GRAPH_DATA = {
    "Okra": {
        "primary_pts_ratio": [0.25, 0.45, 0.65, 0.55, 0.72, 0.85],
        "secondary_pts_ratio": [0.3, 0.25, 0.4, 0.45, 0.5, 0.42],
        "peak_price": "Rs. 220.00",
        "peak_idx": 5,
        "tip": "[b][color=#49ec13]Market Tip:[/color][/b] Okra supply is low in Matale. Prices expected to rise next week."
    },
    "Beans": {
        "primary_pts_ratio": [0.4, 0.35, 0.52, 0.68, 0.78, 0.95],
        "secondary_pts_ratio": [0.25, 0.3, 0.4, 0.35, 0.45, 0.5],
        "peak_price": "Rs. 380.00",
        "peak_idx": 5,
        "tip": "[b][color=#49ec13]Market Tip:[/color][/b] High demand for Beans in Kandy market. Ideal time for harvest."
    },
    "Cabbage": {
        "primary_pts_ratio": [0.3, 0.38, 0.48, 0.62, 0.72, 0.82],
        "secondary_pts_ratio": [0.2, 0.22, 0.3, 0.35, 0.4, 0.45],
        "peak_price": "Rs. 260.00",
        "peak_idx": 5,
        "tip": "[b][color=#49ec13]Market Tip:[/color][/b] Cabbage export demand increasing by 8.4%. Stable upward trend."
    },
    "Leeks": {
        "primary_pts_ratio": [0.5, 0.45, 0.55, 0.52, 0.6, 0.65],
        "secondary_pts_ratio": [0.4, 0.42, 0.4, 0.45, 0.43, 0.45],
        "peak_price": "Rs. 230.00",
        "peak_idx": 5,
        "tip": "[b][color=#49ec13]Market Tip:[/color][/b] Leeks market price remains steady over the next 14 days."
    },
    "Carrots": {
        "primary_pts_ratio": [0.35, 0.28, 0.7, 0.55, 0.75, 0.9],
        "secondary_pts_ratio": [0.25, 0.15, 0.45, 0.35, 0.5, 0.3],
        "peak_price": "Rs. 340.00",
        "peak_idx": 5,
        "tip": "[b][color=#49ec13]Market Tip:[/color][/b] Carrot prices expected to peak in 4 days. Consider clearing stock soon."
    }
}


class CategoryChip(MDCard):
    """Filter chip widget."""
    def __init__(self, text, is_active, primary_color, on_chip_click=None, **kwargs):
        super().__init__(**kwargs)
        self.text = text
        self.size_hint = (None, None)
        self.size = (dp(110) if len(text) > 8 else dp(90), dp(36))
        self.radius = [dp(18)]
        self.elevation = 0
        self.on_chip_click = on_chip_click

        if is_active:
            self.md_bg_color = get_color_from_hex(primary_color)
            text_color = get_color_from_hex("#152210")
        else:
            self.md_bg_color = get_color_from_hex("#E8FBE6")
            text_color = get_color_from_hex("#2C3B28")

        self.lbl = MDLabel(
            text=text,
            halign="center",
            valign="center",
            font_style="Caption",
            bold=True,
            theme_text_color="Custom",
            text_color=text_color
        )
        self.add_widget(self.lbl)

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            touch.grab(self)
            return True
        return super().on_touch_down(touch)

    def on_touch_up(self, touch):
        if touch.grab_current is self:
            touch.ungrab(self)
            if self.collide_point(*touch.pos):
                if self.on_chip_click:
                    self.on_chip_click(self.text)
            return True
        return super().on_touch_up(touch)


class ForecastGraphWidget(Widget):
    """Renders 30-Day predictive vector price curves dynamically based on selected crop."""
    def __init__(self, primary_color_hex, active_crop="Okra", **kwargs):
        super().__init__(**kwargs)
        self.primary_color_hex = primary_color_hex
        self.active_crop = active_crop
        self.bind(pos=self.update_canvas, size=self.update_canvas)

    def set_crop(self, crop_name):
        if crop_name in CROP_GRAPH_DATA:
            self.active_crop = crop_name
            self.update_canvas()

    def update_canvas(self, *args):
        self.canvas.clear()
        if self.width <= 0 or self.height <= 0:
            return

        crop_info = CROP_GRAPH_DATA.get(self.active_crop, CROP_GRAPH_DATA["Okra"])
        p_ratios = crop_info["primary_pts_ratio"]
        s_ratios = crop_info["secondary_pts_ratio"]

        with self.canvas:
            # 1. Grid horizontal lines
            Color(0.88, 0.92, 0.88, 0.6)
            for i in range(4):
                y_val = self.y + (self.height / 3) * i
                Line(points=[self.x, y_val, self.right, y_val], width=1)

            # 2. Historical Avg Curve (Dashed grey line)
            Color(0.6, 0.64, 0.6, 1)
            b_pts = []
            num_pts = len(s_ratios)
            for idx, r in enumerate(s_ratios):
                px = self.x + (self.width / (num_pts - 1)) * idx
                py = self.y + self.height * r
                b_pts.extend([px, py])
            Line(points=b_pts, width=1.5, dash_length=6, dash_offset=4)

            # 3. Forecast Crop Curve (Smooth green primary line)
            c = get_color_from_hex(self.primary_color_hex)
            Color(c[0], c[1], c[2], 1)
            c_pts = []
            num_pts = len(p_ratios)
            for idx, r in enumerate(p_ratios):
                px = self.x + (self.width / (num_pts - 1)) * idx
                py = self.y + self.height * r
                c_pts.extend([px, py])
            SmoothLine(points=c_pts, width=2.5)

            # 4. Peak highlight point
            peak_idx = crop_info.get("peak_idx", num_pts - 1)
            peak_x = self.x + (self.width / (num_pts - 1)) * peak_idx
            peak_y = self.y + self.height * p_ratios[peak_idx]
            Color(c[0], c[1], c[2], 1)
            Line(circle=(peak_x, peak_y, 4), width=2)


class MarketMoverCard(MDCard):
    """Card representing a top price gainer or loser item."""
    def __init__(self, name, reason, price, trend_val, is_gainer, icon_name, primary_color, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.size_hint_y = None
        self.height = dp(68)
        self.radius = [dp(12)]
        self.elevation = 0.5
        self.padding = (dp(14), dp(10))
        self.spacing = dp(12)
        self.md_bg_color = get_color_from_hex("#FFFFFF")
        self.line_color = get_color_from_hex("#E2E8E2")
        self.line_width = 1

        bg_hex = "#E8FBE6" if is_gainer else "#FFEBEE"
        icon_color_hex = primary_color if is_gainer else "#E53935"

        icon_box = MDCard(
            size_hint=(None, None),
            size=(dp(44), dp(44)),
            radius=[dp(10)],
            elevation=0,
            md_bg_color=get_color_from_hex(bg_hex),
            pos_hint={"center_y": 0.5}
        )
        icon = MDIcon(
            icon=icon_name,
            theme_text_color="Custom",
            text_color=get_color_from_hex(icon_color_hex),
            font_size=dp(22),
            pos_hint={"center_x": 0.5, "center_y": 0.5}
        )
        icon_box.add_widget(icon)
        self.add_widget(icon_box)

        title_box = MDBoxLayout(orientation="vertical", spacing=dp(2), pos_hint={"center_y": 0.5})
        title_lbl = MDLabel(
            text=name,
            bold=True,
            font_style="Body1",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK)
        )
        reason_lbl = MDLabel(
            text=reason,
            font_style="Caption",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#666666")
        )
        title_box.add_widget(title_lbl)
        title_box.add_widget(reason_lbl)
        self.add_widget(title_box)

        right_box = MDBoxLayout(orientation="vertical", spacing=dp(2), size_hint_x=None, width=dp(100), pos_hint={"center_y": 0.5})
        price_lbl = MDLabel(
            text=f"Rs. {price}/kg",
            bold=True,
            font_style="Body2",
            halign="right",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK)
        )

        trend_bg_hex = "#E8FBE6" if is_gainer else "#FFEBEE"
        trend_color_hex = primary_color if is_gainer else "#E53935"
        trend_prefix = "+" if is_gainer else "-"
        t_icon_name = "trending-up" if is_gainer else "trending-down"

        trend_pill = MDCard(
            orientation="horizontal",
            radius=[dp(4)],
            elevation=0,
            md_bg_color=get_color_from_hex(trend_bg_hex),
            size_hint=(None, None),
            size=(dp(68), dp(20)),
            pos_hint={"right": 1},
            padding=(dp(4), 0),
            spacing=dp(2)
        )
        t_icon = MDIcon(
            icon=t_icon_name,
            theme_text_color="Custom",
            text_color=get_color_from_hex(trend_color_hex),
            font_size=dp(12),
            pos_hint={"center_y": 0.5}
        )
        t_lbl = MDLabel(
            text=f"{trend_prefix}{trend_val}%",
            bold=True,
            font_style="Caption",
            font_size=dp(10),
            theme_text_color="Custom",
            text_color=get_color_from_hex(trend_color_hex),
            halign="center",
            pos_hint={"center_y": 0.5}
        )
        trend_pill.add_widget(t_icon)
        trend_pill.add_widget(t_lbl)

        right_box.add_widget(price_lbl)
        right_box.add_widget(trend_pill)
        self.add_widget(right_box)


class InsightsScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "insights"
        self.md_bg_color = get_color_from_hex(BACKGROUND_LIGHT)
        self.active_category = "Okra"
        self._build_ui()

    def _build_ui(self):
        root = MDBoxLayout(orientation="vertical", md_bg_color=get_color_from_hex(BACKGROUND_LIGHT))

        # ── Header ──────────────────────────────────────────────────────────
        header = MDBoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(64),
            padding=(dp(16), dp(8)),
            spacing=dp(10)
        )
        border_bottom = MDCard(size_hint_y=None, height=dp(1), md_bg_color=get_color_from_hex("#E2E8E2"), elevation=0)

        left_header = MDBoxLayout(orientation="vertical", spacing=dp(2), pos_hint={"center_y": 0.5})
        title_lbl = MDLabel(
            text="Market Insights",
            bold=True,
            font_style="H5",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK)
        )
        sub_lbl = MDLabel(
            text="Trader & Farmer Intelligence",
            font_style="Caption",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#666666")
        )
        left_header.add_widget(title_lbl)
        left_header.add_widget(sub_lbl)
        header.add_widget(left_header)

        right_actions = MDBoxLayout(orientation="horizontal", spacing=dp(8), size_hint_x=None, width=dp(96), pos_hint={"center_y": 0.5})
        bell_btn = MDIconButton(
            icon="bell",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK),
            pos_hint={"center_y": 0.5}
        )
        bell_btn.bind(on_release=lambda *x: show_message("Market notifications coming soon!"))
        right_actions.add_widget(bell_btn)

        avatar_card = MDCard(
            size_hint=(None, None),
            size=(dp(40), dp(40)),
            radius=[dp(20)],
            elevation=0,
            line_color=get_color_from_hex(PRIMARY),
            line_width=2,
            md_bg_color=get_color_from_hex(PRIMARY),
            pos_hint={"center_y": 0.5}
        )
        avatar_icon = MDIcon(
            icon="account",
            theme_text_color="Custom",
            text_color=get_color_from_hex(BACKGROUND_DARK),
            font_size=dp(22),
            pos_hint={"center_x": 0.5, "center_y": 0.5}
        )
        avatar_card.add_widget(avatar_icon)
        right_actions.add_widget(avatar_card)
        header.add_widget(right_actions)

        root.add_widget(header)
        root.add_widget(border_bottom)

        # ── Sticky Search & Filters ──────────────────────────────────────────
        sticky_box = MDBoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(112),
            padding=(dp(16), dp(12)),
            spacing=dp(12),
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
            hint_text="Search vegetables, markets, or trends...",
            background_color=[0, 0, 0, 0],
            foreground_color=get_color_from_hex(TEXT_DARK),
            multiline=False,
            font_size=dp(14),
            padding=(dp(2), dp(12))
        )
        search_bar.add_widget(search_icon)
        search_bar.add_widget(search_input)
        sticky_box.add_widget(search_bar)

        # Vegetable Chips Scroll
        self.chips_scroll = ScrollView(do_scroll_y=False, do_scroll_x=True, size_hint_y=None, height=dp(40))
        self.chips_layout = MDBoxLayout(orientation="horizontal", spacing=dp(8), size_hint_x=None)
        self.chips_layout.bind(minimum_width=self.chips_layout.setter("width"))
        self.rebuild_chips()
        self.chips_scroll.add_widget(self.chips_layout)
        sticky_box.add_widget(self.chips_scroll)

        root.add_widget(sticky_box)

        # ── Scroll Body ──────────────────────────────────────────────────────
        scroll = ScrollView(do_scroll_x=False, do_scroll_y=True)
        scroll_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(20),
            padding=(dp(16), dp(8), dp(16), dp(130)),
            size_hint_y=None
        )
        scroll_layout.bind(minimum_height=scroll_layout.setter("height"))

        # ── Section 1: 30-Day Forecast ────────────────────────────────────────
        forecast_section = MDBoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
        forecast_section.bind(minimum_height=forecast_section.setter("height"))

        forecast_hdr = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(32))
        hdr_title_box = MDBoxLayout(orientation="vertical", spacing=dp(1))
        f_title = MDLabel(
            text="30-Day Forecast",
            bold=True,
            font_style="H6",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK)
        )
        f_sub = MDLabel(
            text="Predictive price analysis",
            font_style="Caption",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#666666")
        )
        hdr_title_box.add_widget(f_title)
        hdr_title_box.add_widget(f_sub)
        forecast_hdr.add_widget(hdr_title_box)

        # Legend
        legend_box = MDBoxLayout(orientation="horizontal", spacing=dp(12), size_hint_x=None, width=dp(160), pos_hint={"center_y": 0.5})
        leg1 = MDBoxLayout(orientation="horizontal", spacing=dp(4), pos_hint={"center_y": 0.5})
        dot1 = MDCard(size_hint=(None, None), size=(dp(8), dp(8)), radius=[dp(4)], md_bg_color=get_color_from_hex(PRIMARY), elevation=0, pos_hint={"center_y": 0.5})
        self.legend_crop_lbl = MDLabel(text="Okra", font_style="Caption", bold=True, font_size=dp(10), theme_text_color="Custom", text_color=get_color_from_hex(TEXT_DARK), pos_hint={"center_y": 0.5})
        leg1.add_widget(dot1)
        leg1.add_widget(self.legend_crop_lbl)

        leg2 = MDBoxLayout(orientation="horizontal", spacing=dp(4), pos_hint={"center_y": 0.5})
        dot2 = MDCard(size_hint=(None, None), size=(dp(8), dp(8)), radius=[dp(4)], md_bg_color=get_color_from_hex("#9BA29B"), elevation=0, pos_hint={"center_y": 0.5})
        lbl2 = MDLabel(text="Hist. Avg", font_style="Caption", bold=True, font_size=dp(10), theme_text_color="Custom", text_color=get_color_from_hex(TEXT_DARK), pos_hint={"center_y": 0.5})
        leg2.add_widget(dot2)
        leg2.add_widget(lbl2)

        legend_box.add_widget(leg1)
        legend_box.add_widget(leg2)
        forecast_hdr.add_widget(legend_box)
        forecast_section.add_widget(forecast_hdr)

        # Graph Card
        graph_card = MDCard(
            orientation="vertical",
            padding=dp(14),
            spacing=dp(8),
            radius=[dp(12)],
            elevation=0.5,
            md_bg_color=get_color_from_hex("#FFFFFF"),
            line_color=get_color_from_hex("#E2E8E2"),
            line_width=1,
            size_hint_y=None,
            height=dp(210)
        )

        # Top Peak Badge inside Graph
        peak_bar = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(24), pos_hint={"right": 1})
        peak_badge = MDCard(
            radius=[dp(4)],
            elevation=0,
            md_bg_color=get_color_from_hex(BACKGROUND_DARK),
            size_hint=(None, None),
            size=(dp(80), dp(22)),
            pos_hint={"right": 1}
        )
        self.peak_lbl = MDLabel(
            text="Rs. 220.00",
            halign="center",
            valign="center",
            font_style="Caption",
            bold=True,
            font_size=dp(10),
            theme_text_color="Custom",
            text_color=get_color_from_hex("#FFFFFF")
        )
        peak_badge.add_widget(self.peak_lbl)
        peak_bar.add_widget(peak_badge)
        graph_card.add_widget(peak_bar)

        # Native Line Graph Widget
        self.graph_widget = ForecastGraphWidget(primary_color_hex=PRIMARY, active_crop="Okra", size_hint=(1, 1))
        graph_card.add_widget(self.graph_widget)

        # X-Axis Labels Row
        axis_row = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(16))
        for milestone in ["Today", "Day 10", "Day 20", "Day 30"]:
            lbl = MDLabel(
                text=milestone,
                font_style="Caption",
                font_size=dp(10),
                bold=True,
                theme_text_color="Custom",
                text_color=get_color_from_hex("#9BA29B"),
                halign="center"
            )
            axis_row.add_widget(lbl)
        graph_card.add_widget(axis_row)

        forecast_section.add_widget(graph_card)
        scroll_layout.add_widget(forecast_section)

        # ── Section 2: Market Movers ─────────────────────────────────────────
        movers_section = MDBoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
        movers_section.bind(minimum_height=movers_section.setter("height"))

        movers_hdr = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(28))
        movers_title = MDLabel(
            text="Market Movers",
            bold=True,
            font_style="H6",
            theme_text_color="Custom",
            text_color=get_color_from_hex(TEXT_DARK)
        )
        view_all_lbl = MDLabel(
            text="View All",
            halign="right",
            bold=True,
            font_style="Caption",
            theme_text_color="Custom",
            text_color=get_color_from_hex(PRIMARY)
        )
        movers_hdr.add_widget(movers_title)
        movers_hdr.add_widget(view_all_lbl)
        movers_section.add_widget(movers_hdr)

        movers_list = [
            ("Okra (Bandakka)", "Regional Supply Low", "180.00", "12.8", True, "sprout"),
            ("Beans (Bonchi)", "High Influx Today", "320.00", "4.2", False, "basket"),
            ("Cabbage (Gowa)", "Export Pull Increase", "240.00", "8.4", True, "tree"),
            ("Leeks", "Weather Impacts", "190.00", "1.8", False, "weather-lightning"),
            ("Carrots (Carat)", "High Market Demand", "280.00", "6.5", True, "grain")
        ]

        for name, reason, price, trend_val, is_gainer, icon_name in movers_list:
            mover_card = MarketMoverCard(
                name=name,
                reason=reason,
                price=price,
                trend_val=trend_val,
                is_gainer=is_gainer,
                icon_name=icon_name,
                primary_color=PRIMARY
            )
            movers_section.add_widget(mover_card)

        scroll_layout.add_widget(movers_section)
        scroll.add_widget(scroll_layout)

        main_relative = RelativeLayout()
        main_relative.add_widget(scroll)

        # ── Floating Market Tip Banner Card ──────────────────────────────────
        self.tip_card = MDCard(
            orientation="horizontal",
            radius=[dp(12)],
            elevation=4,
            md_bg_color=get_color_from_hex(BACKGROUND_DARK),
            size_hint=(None, None),
            size=(dp(340), dp(54)),
            pos_hint={"center_x": 0.5, "y": 0.02},
            padding=(dp(12), dp(8)),
            spacing=dp(10)
        )
        tip_icon_box = MDCard(
            size_hint=(None, None),
            size=(dp(32), dp(32)),
            radius=[dp(8)],
            elevation=0,
            md_bg_color=get_color_from_hex("#2C3B28"),
            pos_hint={"center_y": 0.5}
        )
        tip_icon = MDIcon(
            icon="lightbulb-on",
            theme_text_color="Custom",
            text_color=get_color_from_hex(PRIMARY),
            font_size=dp(18),
            pos_hint={"center_x": 0.5, "center_y": 0.5}
        )
        tip_icon_box.add_widget(tip_icon)
        self.tip_card.add_widget(tip_icon_box)

        self.tip_lbl = MDLabel(
            text=CROP_GRAPH_DATA["Okra"]["tip"],
            markup=True,
            font_style="Caption",
            font_size=dp(11),
            theme_text_color="Custom",
            text_color=get_color_from_hex("#FFFFFF"),
            pos_hint={"center_y": 0.5}
        )
        self.tip_card.add_widget(self.tip_lbl)

        close_btn = MDIconButton(
            icon="close",
            theme_text_color="Custom",
            text_color=get_color_from_hex("#888888"),
            pos_hint={"center_y": 0.5}
        )
        close_btn.bind(on_release=lambda *x: self.dismiss_tip())
        self.tip_card.add_widget(close_btn)

        main_relative.add_widget(self.tip_card)
        root.add_widget(main_relative)

        # ── Bottom Navigation & Home Indicator ───────────────────────────────
        nav_container = MDBoxLayout(orientation="vertical", size_hint_y=None, height=dp(84), md_bg_color=get_color_from_hex("#FFFFFF"))
        border_line = MDCard(size_hint_y=None, height=dp(1), md_bg_color=get_color_from_hex("#E2E8E2"), elevation=0)
        nav_container.add_widget(border_line)

        nav_bar = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(52))
        tab_home = NavItem("Home", "home", False, PRIMARY, self.on_tab_clicked)
        tab_insights = NavItem("Insights", "chart-line", True, PRIMARY, self.on_tab_clicked)
        tab_market = NavItem("Market", "storefront", False, PRIMARY, self.on_tab_clicked)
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
            md_bg_color=get_color_from_hex(TEXT_DARK),
            elevation=0,
            pos_hint={"center_x": 0.5}
        )
        indicator_box.add_widget(indicator)
        nav_container.add_widget(indicator_box)

        root.add_widget(nav_container)
        self.add_widget(root)

    def dismiss_tip(self):
        if hasattr(self, "tip_card") and self.tip_card.parent:
            self.tip_card.parent.remove_widget(self.tip_card)

    def rebuild_chips(self):
        self.chips_layout.clear_widgets()
        for cat in ["Okra", "Beans", "Cabbage", "Leeks", "Carrots"]:
            chip = CategoryChip(
                text=cat,
                is_active=(cat == self.active_category),
                primary_color=PRIMARY,
                on_chip_click=self.on_category_select
            )
            self.chips_layout.add_widget(chip)

    def on_category_select(self, category_name):
        self.active_category = category_name
        self.rebuild_chips()
        self.update_crop_forecast(category_name)
        show_message(f"Forecast updated for {category_name}")

    def update_crop_forecast(self, crop_name):
        if crop_name in CROP_GRAPH_DATA:
            data = CROP_GRAPH_DATA[crop_name]
            self.graph_widget.set_crop(crop_name)
            self.peak_lbl.text = data["peak_price"]
            self.legend_crop_lbl.text = crop_name
            self.tip_lbl.text = data["tip"]

    def on_tab_clicked(self, tab_name):
        if tab_name == "Home":
            self.manager.current = "dashboard"
        elif tab_name == "Market":
            self.manager.current = "market"
        elif tab_name == "Profile":
            self.manager.current = "profile"
        elif tab_name == "Insights":
            pass  # already here
        else:
            show_message(f"Navigating to {tab_name}...")
