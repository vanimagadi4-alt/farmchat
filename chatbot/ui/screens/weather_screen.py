"""Screen 5: Weather & Farming Advisories (OpenWeatherMap API + offline demo fallback)."""

from __future__ import annotations

import threading

from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

import config
from backend.localization import tr
from ui.widgets import PrimaryButton, RoundedCard, TopHeader, WrappedLabel, make_section_title


class WeatherScreen(Screen):
    """Displays current weather, forecast cards, and weather-based farming guidance."""

    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.city_input: TextInput | None = None
        self.content_box: BoxLayout | None = None
        self._last_weather: dict | None = None
        self.rebuild_ui()

    def refresh(self) -> None:
        if self._last_weather is None:
            city = self.app.db.get_preference("city", config.DEFAULT_CITY) or config.DEFAULT_CITY
            if self.city_input:
                self.city_input.text = city
            self._load_weather(city)
        else:
            self._render_weather(self._last_weather)

    def rebuild_ui(self) -> None:
        self.clear_widgets()
        lang = self.app.lang
        font = self.app.font_name
        default_city = self.app.db.get_preference("city", config.DEFAULT_CITY) or config.DEFAULT_CITY

        root = BoxLayout(orientation="vertical")
        header = TopHeader(
            title_text=tr("nav_weather", lang),
            show_back=True,
            on_back=self.app.go_home,
            font_name=font,
        )
        header.back_btn.text = tr("back", lang)
        root.add_widget(header)

        # City input row
        search_bar = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(56),
            padding=[dp(12), dp(8), dp(12), dp(6)],
            spacing=dp(8),
        )
        self.city_input = TextInput(
            text=default_city,
            hint_text=tr("weather_city_hint", lang),
            font_size=dp(14),
            font_name=font,
            on_text_validate=lambda inst: self._load_weather(inst.text),
        )
        fetch_btn = PrimaryButton(
            text=tr("fetch_weather", lang),
            btn_color=list(config.COLORS["info"]),
            size_hint=(None, 1),
            width=dp(118),
            font_size=dp(13),
            font_name=font,
        )
        fetch_btn.bind(on_release=lambda *a: self._load_weather(self.city_input.text))
        search_bar.add_widget(self.city_input)
        search_bar.add_widget(fetch_btn)
        root.add_widget(search_bar)

        scroll = ScrollView(do_scroll_x=False)
        self.content_box = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            padding=[dp(12), dp(8), dp(12), dp(18)],
            spacing=dp(10),
        )
        self.content_box.bind(minimum_height=self.content_box.setter("height"))
        scroll.add_widget(self.content_box)
        root.add_widget(scroll)

        self.add_widget(root)
        if self._last_weather:
            self._render_weather(self._last_weather)
        else:
            self._load_weather(default_city)

    def _load_weather(self, city: str) -> None:
        api_key = self.app.db.get_preference("openweather_api_key", "") or ""
        if self.content_box is not None:
            self.content_box.clear_widgets()
            self.content_box.add_widget(
                WrappedLabel(text="Loading weather...", font_name=self.app.font_name)
            )

        def _worker():
            data = self.app.weather_service.get_weather(city=city, api_key=api_key)
            Clock.schedule_once(lambda dt: self._render_weather(data))

        threading.Thread(target=_worker, daemon=True).start()

    def _render_weather(self, data: dict) -> None:
        self._last_weather = data
        if self.content_box is None:
            return
        self.content_box.clear_widgets()
        lang = self.app.lang
        font = self.app.font_name

        # Source status badge (Live vs Demo)
        status_bg = (1.0, 0.96, 0.88, 1.0) if data.get("is_demo") else list(config.COLORS["surface_alt"])
        status_border = list(config.COLORS["warning"]) if data.get("is_demo") else list(config.COLORS["primary_light"])
        status_text = tr("demo_mode_note", lang) if data.get("is_demo") else tr("live_mode_note", lang)

        badge = RoundedCard(
            orientation="vertical",
            bg_color=status_bg,
            border_color=status_border,
            size_hint_y=None,
            padding=[dp(10), dp(6), dp(10), dp(6)],
        )
        b_lbl = WrappedLabel(text=status_text, font_size=dp(11.5), font_name=font)
        badge.add_widget(b_lbl)
        b_lbl.bind(height=lambda *a: setattr(badge, "height", b_lbl.height + dp(14)))
        badge.height = dp(38)
        self.content_box.add_widget(badge)

        # Current weather hero card
        hero = RoundedCard(
            orientation="vertical",
            bg_color=list(config.COLORS["info"]),
            border_color=list(config.COLORS["info"]),
            radius_dp=16,
            size_hint_y=None,
            height=dp(146),
            padding=[dp(16), dp(12), dp(16), dp(12)],
            spacing=dp(4),
        )
        hero.add_widget(
            Label(
                text=f"{data['city']}, {data.get('country', '')}",
                font_size=dp(17),
                bold=True,
                color=config.COLORS["white"],
                font_name=font,
                size_hint_y=None,
                height=dp(26),
            )
        )
        hero.add_widget(
            Label(
                text=f"{data['temp_c']} °C",
                font_size=dp(36),
                bold=True,
                color=config.COLORS["white"],
                font_name=font,
                size_hint_y=None,
                height=dp(46),
            )
        )
        hero.add_widget(
            Label(
                text=f"{data['condition']}  |  Humidity: {data['humidity']}%  |  Wind: {data['wind_kmh']} km/h",
                font_size=dp(12.5),
                color=(0.90, 0.96, 1.0, 1.0),
                font_name=font,
                size_hint_y=None,
                height=dp(24),
            )
        )
        hero.add_widget(
            Label(
                text=f"Updated: {data.get('fetched_at', '')}  |  Rain (1h): {data.get('rain_mm', 0)} mm",
                font_size=dp(11),
                color=(0.82, 0.92, 1.0, 1.0),
                font_name=font,
                size_hint_y=None,
                height=dp(20),
            )
        )
        self.content_box.add_widget(hero)

        # Farming weather advisory card
        self.content_box.add_widget(make_section_title(tr("farming_advice", lang), font_name=font))
        adv_card = RoundedCard(
            orientation="vertical",
            bg_color=list(config.COLORS["surface_alt"]),
            size_hint_y=None,
            padding=[dp(12), dp(10), dp(12), dp(10)],
        )
        adv_text = "\n".join(f"• {tip}" for tip in data.get("advice", []))
        adv_lbl = WrappedLabel(text=adv_text, font_size=dp(13), font_name=font)
        adv_card.add_widget(adv_lbl)
        adv_lbl.bind(height=lambda *a: setattr(adv_card, "height", adv_lbl.height + dp(22)))
        adv_card.height = dp(64)
        self.content_box.add_widget(adv_card)

        # 5-day forecast cards
        forecast = data.get("forecast", [])
        if forecast:
            self.content_box.add_widget(make_section_title(tr("forecast_5day", lang), font_name=font))
            for day in forecast:
                row_card = RoundedCard(
                    orientation="horizontal",
                    size_hint_y=None,
                    height=dp(58),
                    padding=[dp(12), dp(6), dp(12), dp(6)],
                )
                row_card.add_widget(
                    Label(
                        text=day["date"],
                        font_size=dp(12.5),
                        bold=True,
                        color=config.COLORS["text_dark"],
                        font_name=font,
                        size_hint_x=0.30,
                    )
                )
                row_card.add_widget(
                    Label(
                        text=day["condition"],
                        font_size=dp(12),
                        color=config.COLORS["text_muted"],
                        font_name=font,
                        size_hint_x=0.42,
                    )
                )
                row_card.add_widget(
                    Label(
                        text=(
                            f"{day['temp_c']}°C / {day['humidity']}%\n"
                            f"Rain {day.get('rain_mm', 0)} mm | "
                            f"up to {round(day.get('rain_probability', 0) * 100)}%"
                        ),
                        font_size=dp(10.5),
                        bold=True,
                        color=config.COLORS["info"],
                        font_name=font,
                        size_hint_x=0.32,
                    )
                )
                self.content_box.add_widget(row_card)
