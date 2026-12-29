"""Reusable agricultural-themed Kivy widgets (rounded cards, bubbles, headers, buttons)."""

from __future__ import annotations

from kivy.graphics import Color, Line, RoundedRectangle
from kivy.metrics import dp
from kivy.properties import BooleanProperty, ListProperty, NumericProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label

import config


class RoundedCard(BoxLayout):
    """Clean white (or tinted) card container with rounded corners and subtle border."""

    bg_color = ListProperty(list(config.COLORS["surface"]))
    border_color = ListProperty(list(config.COLORS["border"]))
    radius_dp = NumericProperty(14)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            self._bg_color_instr = Color(*self.bg_color)
            self._bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(self.radius_dp)])
            self._border_color_instr = Color(*self.border_color)
            self._border_line = Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, dp(self.radius_dp)),
                width=1.0,
            )
        self.bind(pos=self._update_canvas, size=self._update_canvas, bg_color=self._update_colors, border_color=self._update_colors)

    def _update_canvas(self, *args):
        r = dp(self.radius_dp)
        self._bg_rect.pos = self.pos
        self._bg_rect.size = self.size
        self._bg_rect.radius = [r]
        self._border_line.rounded_rectangle = (self.x, self.y, self.width, self.height, r)

    def _update_colors(self, *args):
        self._bg_color_instr.rgba = self.bg_color
        self._border_color_instr.rgba = self.border_color


class PrimaryButton(Button):
    """Rounded forest-green action button."""

    btn_color = ListProperty(list(config.COLORS["primary_mid"]))
    radius_dp = NumericProperty(10)

    def __init__(self, **kwargs):
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_down", "")
        kwargs.setdefault("background_color", (0, 0, 0, 0))
        kwargs.setdefault("color", config.COLORS["white"])
        kwargs.setdefault("bold", True)
        super().__init__(**kwargs)
        with self.canvas.before:
            self._c = Color(*self.btn_color)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(self.radius_dp)])
        self.bind(pos=self._sync, size=self._sync, btn_color=self._sync, state=self._sync)

    def _sync(self, *args):
        r, g, b, a = self.btn_color
        if self.state == "down":
            self._c.rgba = (max(0.0, r - 0.08), max(0.0, g - 0.08), max(0.0, b - 0.08), a)
        else:
            self._c.rgba = (r, g, b, a)
        self._rect.pos = self.pos
        self._rect.size = self.size
        self._rect.radius = [dp(self.radius_dp)]


class TopHeader(BoxLayout):
    """Consistent green top navigation bar with optional Back button and screen title."""

    title_text = StringProperty("Smart Farming")
    show_back = BooleanProperty(True)

    def __init__(self, title_text: str = "", show_back: bool = True, on_back=None, font_name: str = "Roboto", **kwargs):
        kwargs.setdefault("orientation", "horizontal")
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(56))
        kwargs.setdefault("padding", [dp(12), dp(8), dp(12), dp(8)])
        kwargs.setdefault("spacing", dp(10))
        super().__init__(**kwargs)

        with self.canvas.before:
            Color(*config.COLORS["primary"])
            self._bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[0, 0, dp(14), dp(14)])
        self.bind(pos=self._sync, size=self._sync)

        self.back_btn = None
        if show_back:
            self.back_btn = PrimaryButton(
                text="< Back",
                btn_color=list(config.COLORS["primary_mid"]),
                size_hint=(None, 1),
                width=dp(84),
                font_size=dp(13),
                font_name=font_name,
            )
            if on_back:
                self.back_btn.bind(on_release=on_back)
            self.add_widget(self.back_btn)

        self.title_label = Label(
            text=title_text,
            color=config.COLORS["white"],
            font_size=dp(17),
            bold=True,
            halign="left",
            valign="middle",
            font_name=font_name,
        )
        self.title_label.bind(size=lambda inst, sz: setattr(inst, "text_size", sz))
        self.add_widget(self.title_label)

    def _sync(self, *args):
        self._bg.pos = self.pos
        self._bg.size = self.size


class WrappedLabel(Label):
    """Auto-height label that wraps cleanly inside scrollable layouts."""

    def __init__(self, **kwargs):
        kwargs.setdefault("halign", "left")
        kwargs.setdefault("valign", "top")
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("color", config.COLORS["text_dark"])
        super().__init__(**kwargs)
        self.bind(width=self._update_text_size, texture_size=self._update_height)

    def _update_text_size(self, *args):
        if self.width > 0:
            self.text_size = (self.width, None)

    def _update_height(self, *args):
        self.height = max(dp(18), self.texture_size[1] + dp(4))


class ChatBubble(BoxLayout):
    """Aligned chat bubble (right green for user, left white for assistant)."""

    def __init__(
        self,
        text: str,
        is_user: bool = False,
        meta_text: str = "",
        font_name: str = "Roboto",
        **kwargs,
    ):
        kwargs.setdefault("orientation", "horizontal")
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("padding", [dp(6), dp(3), dp(6), dp(3)])
        super().__init__(**kwargs)

        bubble_color = (
            list(config.COLORS["user_bubble"]) if is_user else list(config.COLORS["bot_bubble"])
        )
        border_color = (
            list(config.COLORS["primary"]) if is_user else list(config.COLORS["border"])
        )
        text_color = config.COLORS["white"] if is_user else config.COLORS["text_dark"]
        meta_color = (0.85, 0.96, 0.85, 1.0) if is_user else config.COLORS["text_muted"]

        card = RoundedCard(
            orientation="vertical",
            bg_color=bubble_color,
            border_color=border_color,
            radius_dp=14,
            size_hint=(0.82, None),
            padding=[dp(12), dp(8), dp(12), dp(8)],
            spacing=dp(4),
        )

        msg_label = WrappedLabel(
            text=text,
            color=text_color,
            font_size=dp(14),
            font_name=font_name,
        )
        card.add_widget(msg_label)

        total_height_widgets = [msg_label]
        if meta_text:
            meta_label = WrappedLabel(
                text=meta_text,
                color=meta_color,
                font_size=dp(10.5),
                font_name=font_name,
            )
            card.add_widget(meta_label)
            total_height_widgets.append(meta_label)

        def _resize_bubble(*args):
            h = sum(w.height for w in total_height_widgets) + dp(20)
            card.height = h
            self.height = h + dp(6)

        for w in total_height_widgets:
            w.bind(height=_resize_bubble)
        _resize_bubble()

        spacer = BoxLayout(size_hint=(0.18, 1))
        if is_user:
            self.add_widget(spacer)
            self.add_widget(card)
        else:
            self.add_widget(card)
            self.add_widget(spacer)


def make_section_title(text: str, font_name: str = "Roboto", color=None) -> WrappedLabel:
    return WrappedLabel(
        text=text,
        font_size=dp(15),
        bold=True,
        font_name=font_name,
        color=color or config.COLORS["primary"],
    )
