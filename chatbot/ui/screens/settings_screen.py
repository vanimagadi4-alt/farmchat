"""Screen 8: Settings, Language Selection (EN/KN/HI), City, API Key & AI Model Status."""

from __future__ import annotations

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

import config
from backend.localization import tr
from ui.widgets import PrimaryButton, RoundedCard, TopHeader, WrappedLabel, make_section_title


class SettingsScreen(Screen):
    """Configures multilingual preference, default weather city, and optional API key."""

    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.city_input: TextInput | None = None
        self.api_input: TextInput | None = None
        self.status_label: Label | None = None
        self.rebuild_ui()

    def refresh(self) -> None:
        self.rebuild_ui()

    def rebuild_ui(self) -> None:
        self.clear_widgets()
        lang = self.app.lang
        font = self.app.font_name

        root = BoxLayout(orientation="vertical")
        header = TopHeader(
            title_text=tr("nav_settings", lang),
            show_back=True,
            on_back=self.app.go_home,
            font_name=font,
        )
        header.back_btn.text = tr("back", lang)
        root.add_widget(header)

        scroll = ScrollView(do_scroll_x=False)
        body = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            padding=[dp(14), dp(12), dp(14), dp(20)],
            spacing=dp(12),
        )
        body.bind(minimum_height=body.setter("height"))

        # Language selection card
        body.add_widget(make_section_title(tr("select_language", lang), font_name=font))
        lang_card = RoundedCard(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(62),
            padding=[dp(10), dp(10), dp(10), dp(10)],
            spacing=dp(8),
        )
        for code, title in [("en", "English"), ("kn", "ಕನ್ನಡ"), ("hi", "हिंदी")]:
            is_selected = code == lang
            btn = PrimaryButton(
                text=title,
                btn_color=list(config.COLORS["primary"] if is_selected else config.COLORS["surface_alt"]),
                color=config.COLORS["white"] if is_selected else config.COLORS["text_dark"],
                font_size=dp(14),
                font_name=font,
            )
            btn.bind(on_release=lambda inst, c=code: self.app.set_language(c))
            lang_card.add_widget(btn)
        body.add_widget(lang_card)

        # Weather Preferences card
        pref_card = RoundedCard(
            orientation="vertical",
            size_hint_y=None,
            height=dp(212),
            padding=[dp(12), dp(12), dp(12), dp(12)],
            spacing=dp(8),
        )
        pref_card.add_widget(
            WrappedLabel(text=tr("default_city", lang), font_size=dp(13.5), bold=True, font_name=font)
        )
        self.city_input = TextInput(
            text=self.app.db.get_preference("city", config.DEFAULT_CITY) or config.DEFAULT_CITY,
            font_size=dp(14),
            font_name=font,
            size_hint_y=None,
            height=dp(42),
        )
        pref_card.add_widget(self.city_input)

        pref_card.add_widget(
            WrappedLabel(text=tr("api_key_label", lang), font_size=dp(13.5), bold=True, font_name=font)
        )
        self.api_input = TextInput(
            text=self.app.db.get_preference("openweather_api_key", "") or "",
            password=True,
            font_size=dp(14),
            font_name=font,
            size_hint_y=None,
            height=dp(42),
        )
        pref_card.add_widget(self.api_input)

        save_btn = PrimaryButton(
            text=tr("save", lang),
            btn_color=list(config.COLORS["primary_mid"]),
            size_hint_y=None,
            height=dp(42),
            font_size=dp(14),
            font_name=font,
        )
        save_btn.bind(on_release=self._save_preferences)
        pref_card.add_widget(save_btn)
        body.add_widget(pref_card)

        self.status_label = Label(
            text="",
            font_size=dp(13),
            color=config.COLORS["primary_mid"],
            font_name=font,
            size_hint_y=None,
            height=dp(24),
        )
        body.add_widget(self.status_label)

        # AI Model & System Status card
        body.add_widget(make_section_title(tr("model_info", lang), font_name=font))
        metrics = self.app.chatbot.metrics or {}
        acc = metrics.get("test_accuracy", 0.0)
        cv_acc = metrics.get("cv_mean_accuracy", 0.0)
        voice_status = "Installed" if self.app.voice_service.is_available() else "Optional (not installed)"

        info_card = RoundedCard(
            orientation="vertical",
            bg_color=list(config.COLORS["surface_alt"]),
            size_hint_y=None,
            padding=[dp(12), dp(10), dp(12), dp(10)],
        )
        info_lbl = WrappedLabel(
            text=(
                f"Algorithm: TF-IDF (Word + Char) + Logistic Regression\n"
                f"Intents: {metrics.get('num_intents', 'N/A')}  |  "
                f"Training Samples: {metrics.get('total_samples', 'N/A')}\n"
                f"Hold-out Accuracy: {acc * 100:.2f}%  |  CV Mean: {cv_acc * 100:.2f}%\n"
                f"Saved Chats (SQLite): {self.app.db.get_message_count()}\n"
                f"Voice Input: {voice_status}\n"
                f"Trained At: {metrics.get('trained_at', 'N/A')}\n"
                f"App Version: {config.APP_VERSION}"
            ),
            font_size=dp(12.5),
            font_name=font,
        )
        info_card.add_widget(info_lbl)
        info_lbl.bind(height=lambda *a: setattr(info_card, "height", info_lbl.height + dp(22)))
        info_card.height = dp(138)
        body.add_widget(info_card)

        scroll.add_widget(body)
        root.add_widget(scroll)
        self.add_widget(root)

    def _save_preferences(self, *args) -> None:
        if self.city_input is not None:
            city = self.city_input.text.strip() or config.DEFAULT_CITY
            self.app.db.set_preference("city", city)
        if self.api_input is not None:
            key = self.api_input.text.strip()
            self.app.db.set_preference("openweather_api_key", key)
            self.app.weather_service.api_key = key
        # Force weather screen refresh on next visit
        if self.app.sm and "weather" in self.app.sm.screen_names:
            self.app.sm.get_screen("weather")._last_weather = None
        if self.status_label is not None:
            self.status_label.text = tr("saved_msg", self.app.lang)
