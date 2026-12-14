"""Reusable modern ocean-themed Kivy widgets."""
from kivy.metrics import dp, sp
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button

NAVY = (0.025, 0.075, 0.13, 1)
PANEL = (0.055, 0.13, 0.20, 1)
PANEL_ALT = (0.075, 0.18, 0.25, 1)
CYAN = (0.10, 0.72, 0.78, 1)
TEAL = (0.08, 0.48, 0.49, 1)
WHITE = (0.92, 0.97, 0.99, 1)
MUTED = (0.62, 0.74, 0.81, 1)
RED = (0.72, 0.23, 0.24, 1)


def paint(widget, color=PANEL, radius=14):
    with widget.canvas.before:
        widget._bg_color = Color(*color)
        widget._bg_rect = RoundedRectangle(pos=widget.pos, size=widget.size, radius=[dp(radius)])
    widget.bind(pos=lambda obj, val: setattr(obj._bg_rect, 'pos', val),
                size=lambda obj, val: setattr(obj._bg_rect, 'size', val))
    return widget


def make_label(text='', size=15, color=WHITE, bold=False, height=None, halign='left'):
    w = Label(text=text, font_size=sp(size), color=color, bold=bold,
              halign=halign, valign='middle', size_hint_y=None,
              height=dp(height) if height else dp(30))
    w.bind(size=lambda obj, val: setattr(obj, 'text_size', (val[0], None)))
    return w


def add_section(parent, title):
    row = BoxLayout(size_hint_y=None, height=dp(42), padding=[dp(10), 0])
    paint(row, (0.04, 0.20, 0.27, 1), 10)
    row.add_widget(make_label(title.upper(), 14, CYAN, True, 40))
    parent.add_widget(row)
    return row


def add_field(parent, title, value='', integer=False, text_input=False, allow_text=False):
    wrapper = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(76), spacing=dp(4))
    wrapper.add_widget(make_label(title, 13, MUTED, True, 25))
    field = TextInput(text=str(value) if value not in (None, '') else '',
        hint_text='HH:MM' if text_input else 'Enter value', multiline=False,
        # Text fields (e.g. pipeline names) must not use a numeric input filter.
        input_filter=None if (text_input or allow_text) else ('int' if integer else 'float'),
        font_size=sp(16), size_hint_y=None, height=dp(46), padding=[dp(12), dp(10)],
        background_normal='', background_active='', background_color=(0.91, 0.96, 0.98, 1),
        foreground_color=(0.035, 0.10, 0.16, 1), hint_text_color=(0.40, 0.53, 0.60, 1),
        cursor_color=TEAL, selection_color=(0.1, 0.6, 0.7, .35))
    wrapper.add_widget(field); parent.add_widget(wrapper)
    return field


def add_action_button(parent, title, callback, color=None, height=50):
    color = color or TEAL
    button = Button(text=title, font_size=sp(15), bold=True,
        size_hint_y=None, height=dp(height), background_normal='',
        background_down='', background_color=color, color=WHITE)
    button.bind(on_press=callback); parent.add_widget(button)
    return button


def make_card(orientation='vertical', **kwargs):
    # Allow callers to override defaults (e.g. compact horizontal rows).
    kwargs.setdefault('padding', dp(12))
    kwargs.setdefault('spacing', dp(8))
    return paint(BoxLayout(orientation=orientation, **kwargs), PANEL, 14)
