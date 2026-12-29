"""Screen 1: Home Dashboard with greeting, stats, weather snippet, and feature cards."""

from __future__ import annotations

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView

import config
from backend.localization import tr
from ui.widgets import PrimaryButton, RoundedCard, TopHeader, WrappedLabel, make_section_title


class HomeScreen(Screen):
    """Attractive green-and-white mobile dashboard linking to every module."""

    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.rebuild_ui()

    def refresh(self) -> None:
        self.rebuild_ui()

    def rebuild_ui(self) -> None:
        self.clear_widgets()
        lang = self.app.lang
        font = self.app.font_name

        root = BoxLayout(orientation="vertical")
        root.add_widget(TopHeader(title_text=tr("app_title", lang), show_back=False, font_name=font))

        scroll = ScrollView(do_scroll_x=False)
        body = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            padding=[dp(14), dp(12), dp(14), dp(18)],
            spacing=dp(12),
        )
        body.bind(minimum_height=body.setter("height"))

        # Hero greeting card
        hero = RoundedCard(
            orientation="vertical",
            bg_color=list(config.COLORS["primary_mid"]),
            border_color=list(config.COLORS["primary"]),
            radius_dp=16,
            size_hint_y=None,
            padding=[dp(16), dp(14), dp(16), dp(14)],
            spacing=dp(6),
        )
        h1 = WrappedLabel(
            text=tr("greeting_banner", lang),
            font_size=dp(20),
            bold=True,
            color=config.COLORS["white"],
            font_name=font,
        )
        h2 = WrappedLabel(
            text=tr("home_intro", lang),
            font_size=dp(13),
            color=(0.90, 0.98, 0.90, 1.0),
            font_name=font,
        )
        hero.add_widget(h1)
        hero.add_widget(h2)
        h1.bind(height=lambda *a: setattr(hero, "height", h1.height + h2.height + dp(34)))
        h2.bind(height=lambda *a: setattr(hero, "height", h1.height + h2.height + dp(34)))
        hero.height = dp(96)
        body.add_widget(hero)

        # Stats strip (Intents | Accuracy | Saved Chats)
        metrics = self.app.chatbot.metrics or {}
        num_intents = str(metrics.get("num_intents", 26))
        acc_val = metrics.get("test_accuracy")
        acc_text = f"{acc_val * 100:.0f}%" if isinstance(acc_val, (int, float)) else "N/A"
        chat_count = str(self.app.db.get_message_count())

        stats_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(68), spacing=dp(8))
        for value, label in [
            (num_intents, tr("stat_intents", lang)),
            (acc_text, tr("stat_accuracy", lang)),
            (chat_count, tr("total_chats", lang)),
        ]:
            badge = RoundedCard(
                orientation="vertical",
                bg_color=list(config.COLORS["surface"]),
                border_color=list(config.COLORS["border"]),
                radius_dp=12,
                padding=[dp(8), dp(8), dp(8), dp(8)],
            )
            badge.add_widget(
                Label(
                    text=value,
                    font_size=dp(18),
                    bold=True,
                    color=config.COLORS["primary"],
                    font_name=font,
                )
            )
            badge.add_widget(
                Label(
                    text=label,
                    font_size=dp(11),
                    color=config.COLORS["text_muted"],
                    font_name=font,
                )
            )
            stats_row.add_widget(badge)
        body.add_widget(stats_row)

        # Primary CTA button to open AI Chatbot directly
        chat_cta = PrimaryButton(
            text=f"{tr('nav_chat', lang)}  ->  {tr('ask_hint', lang)[:28]}",
            btn_color=list(config.COLORS["primary"]),
            size_hint_y=None,
            height=dp(48),
            font_size=dp(14),
            font_name=font,
        )
        chat_cta.bind(on_release=lambda *a: self.app.navigate("chatbot"))
        body.add_widget(chat_cta)

        body.add_widget(make_section_title(tr("quick_actions", lang), font_name=font))

        # 2-column grid of navigation cards
        grid = GridLayout(cols=2, spacing=dp(10), size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))

        items = [
            ("chatbot", tr("nav_chat", lang), "NLP & ML Assistant", config.COLORS["primary_mid"]),
            ("crops", tr("nav_crops", lang), "Cultivation & Soil", (0.22, 0.56, 0.24, 1.0)),
            ("diseases", tr("nav_diseases", lang), "Symptoms & Care", (0.68, 0.34, 0.14, 1.0)),
            ("weather", tr("nav_weather", lang), "Forecast & Tips", config.COLORS["info"]),
            ("schemes", tr("nav_schemes", lang), "PM-KISAN, PMFBY...", (0.42, 0.30, 0.58, 1.0)),
            ("history", tr("nav_history", lang), f"{chat_count} saved logs", (0.25, 0.45, 0.42, 1.0)),
            ("settings", tr("nav_settings", lang), "EN / ಕನ್ನಡ / हिंदी", (0.35, 0.43, 0.36, 1.0)),
        ]

        for target, title, subtitle, color in items:
            card = RoundedCard(
                orientation="vertical",
                bg_color=list(config.COLORS["surface"]),
                border_color=list(config.COLORS["border"]),
                radius_dp=14,
                size_hint_y=None,
                height=dp(98),
                padding=[dp(10), dp(10), dp(10), dp(10)],
                spacing=dp(6),
            )
            btn = PrimaryButton(
                text=title,
                btn_color=list(color),
                size_hint_y=None,
                height=dp(44),
                font_size=dp(14),
                font_name=font,
            )
            btn.bind(on_release=lambda inst, t=target: self.app.navigate(t))
            sub_lbl = Label(
                text=subtitle,
                font_size=dp(11.5),
                color=config.COLORS["text_muted"],
                font_name=font,
                size_hint_y=None,
                height=dp(24),
            )
            card.add_widget(btn)
            card.add_widget(sub_lbl)
            grid.add_widget(card)

        body.add_widget(grid)

        # Disclaimer footer
        disc_card = RoundedCard(
            orientation="vertical",
            bg_color=list(config.COLORS["surface_alt"]),
            border_color=list(config.COLORS["border"]),
            radius_dp=10,
            size_hint_y=None,
            padding=[dp(12), dp(8), dp(12), dp(8)],
        )
        disc_lbl = WrappedLabel(
            text=tr("disclaimer", lang),
            font_size=dp(11.5),
            color=config.COLORS["text_muted"],
            font_name=font,
        )
        disc_card.add_widget(disc_lbl)
        disc_lbl.bind(height=lambda *a: setattr(disc_card, "height", disc_lbl.height + dp(18)))
        disc_card.height = dp(52)
        body.add_widget(disc_card)

        scroll.add_widget(body)
        root.add_widget(scroll)
        self.add_widget(root)
