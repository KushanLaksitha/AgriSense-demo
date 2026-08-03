"""
AgriSense - Toast/Message Helper

Your installed KivyMD build has a Snackbar implementation whose __init__ no
longer accepts a `text=` keyword (this changed between KivyMD versions - the
"1.2.0" pip package on your machine actually ships a newer, in-progress
Snackbar API that expects child widgets instead of a text kwarg).

Rather than chase a moving target across KivyMD versions, this helper uses
Kivy's built-in Popup widget to show short messages. It works identically
regardless of which KivyMD version is installed.
"""

from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.clock import Clock
from kivy.metrics import dp


def show_message(text: str, duration: float = 2.0):
    """Show a short auto-dismissing message popup."""
    popup = Popup(
        title="",
        separator_height=0,
        content=Label(text=text, halign="center"),
        size_hint=(0.85, 0.2),
        auto_dismiss=True,
    )
    popup.open()
    Clock.schedule_once(lambda dt: popup.dismiss(), duration)
