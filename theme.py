"""
AgriSense - Central Theme Configuration
Colors taken from the AgriSense login UI reference (green agri-tech theme).
Keep every screen importing from here so the whole app stays visually consistent.
"""

# ---- Brand Colors (from AgriSense login mockup) ----
PRIMARY = "#49EC13"          # bright leaf green - buttons, highlights
BACKGROUND_LIGHT = "#F6F8F6"  # light mode background
BACKGROUND_DARK = "#152210"   # dark mode background
NEUTRAL_LIGHT = "#E2E8E2"     # light borders / input backgrounds
NEUTRAL_DARK = "#2C3B28"      # dark borders / input backgrounds
TEXT_DARK = "#1B2417"
TEXT_LIGHT = "#F6F8F6"

# ---- Semantic colors (alerts / risk levels - used with Alert entity) ----
ALERT_LOW = "#8BC34A"
ALERT_MEDIUM = "#FFC107"
ALERT_HIGH = "#FF9800"
ALERT_CRITICAL = "#E53935"

# ---- KivyMD theme keys ----
KIVYMD_THEME = {
    "primary_palette": "LightGreen",   # closest KivyMD palette to #49EC13
    "primary_hue": "500",
    "theme_style": "Light",            # "Light" / "Dark" toggle later
}

# ---- App-wide constants (from SRS/SDS) ----
SUPPORTED_VEGETABLES = ["Okra", "Cabbage", "Beans", "Carrots", "Leeks"]
FORECAST_PERIODS = ["Weekly", "Monthly", "Seasonal"]
USER_ROLES = ["Farmer", "Trader", "Policymaker"]
SRI_LANKA_DISTRICTS = ["Matale", "Kandy"]

SESSION_TIMEOUT_MINUTES = 30  # NFR 15
