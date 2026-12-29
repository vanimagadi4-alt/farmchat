"""Screen 7: SQLite Chat History with search, intent filter, and clear option."""

from __future__ import annotations

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput

import config
from backend.localization import tr
from ui.widgets import PrimaryButton, RoundedCard, TopHeader, WrappedLabel


class HistoryScreen(Screen):
    """Loads saved conversations from SQLite with timestamps and intent metadata."""

    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.search_input: TextInput | None = None
        self.intent_spinner: Spinner | None = None
        self.list_container: BoxLayout | None = None
        self.rebuild_ui()

    def refresh(self) -> None:
        self._refresh_intents()
        self._populate()

    def rebuild_ui(self) -> None:
        self.clear_widgets()
        lang = self.app.lang
        font = self.app.font_name

        root = BoxLayout(orientation="vertical")
        header = TopHeader(
            title_text=tr("nav_history", lang),
            show_back=True,
            on_back=self.app.go_home,
            font_name=font,
        )
        header.back_btn.text = tr("back", lang)
        root.add_widget(header)

        # Search + Intent Filter + Clear bar
        ctrl = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(52),
            padding=[dp(10), dp(8), dp(10), dp(4)],
            spacing=dp(6),
        )
        self.search_input = TextInput(
            hint_text=tr("search_hint", lang),
            font_size=dp(13),
            font_name=font,
            size_hint_x=0.45,
        )
        self.search_input.bind(text=lambda *a: self._populate())

        self.intent_spinner = Spinner(
            text="All",
            values=("All",),
            size_hint_x=0.31,
            font_size=dp(12),
            background_color=config.COLORS["primary_mid"],
            color=config.COLORS["white"],
        )
        self.intent_spinner.bind(text=lambda *a: self._populate())

        clear_btn = PrimaryButton(
            text=tr("clear", lang),
            btn_color=list(config.COLORS["danger"]),
            size_hint_x=0.24,
            font_size=dp(12),
            font_name=font,
        )
        clear_btn.bind(on_release=self._clear_all)

        ctrl.add_widget(self.search_input)
        ctrl.add_widget(self.intent_spinner)
        ctrl.add_widget(clear_btn)
        root.add_widget(ctrl)

        scroll = ScrollView(do_scroll_x=False)
        self.list_container = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            padding=[dp(12), dp(8), dp(12), dp(16)],
            spacing=dp(8),
        )
        self.list_container.bind(minimum_height=self.list_container.setter("height"))
        scroll.add_widget(self.list_container)
        root.add_widget(scroll)

        self.add_widget(root)
        self._refresh_intents()
        self._populate()

    def _refresh_intents(self) -> None:
        if self.intent_spinner is None:
            return
        intents = ["All"] + self.app.db.get_distinct_intents()
        self.intent_spinner.values = tuple(intents)
        if self.intent_spinner.text not in intents:
            self.intent_spinner.text = "All"

    def _populate(self) -> None:
        if self.list_container is None:
            return
        self.list_container.clear_widgets()
        lang = self.app.lang
        font = self.app.font_name

        query = self.search_input.text if self.search_input else ""
        intent_filter = self.intent_spinner.text if self.intent_spinner else "All"
        rows = self.app.db.get_history(limit=100, search_query=query, intent_filter=intent_filter)

        if not rows:
            self.list_container.add_widget(
                WrappedLabel(text=tr("no_history", lang), font_name=font, color=config.COLORS["text_muted"])
            )
            return

        for row in rows:
            card = RoundedCard(
                orientation="vertical",
                size_hint_y=None,
                padding=[dp(12), dp(8), dp(12), dp(8)],
                spacing=dp(4),
            )
            conf_pct = float(row.get("confidence", 0.0)) * 100
            meta = WrappedLabel(
                text=f"{row['timestamp']}   |   {row['intent']} ({conf_pct:.0f}%)   |   {row['language'].upper()}",
                font_size=dp(11),
                color=config.COLORS["primary_mid"],
                bold=True,
                font_name=font,
            )
            user_lbl = WrappedLabel(
                text=f"Q: {row['user_message']}",
                font_size=dp(13),
                bold=True,
                font_name=font,
            )
            bot_lbl = WrappedLabel(
                text=f"A: {row['bot_response']}",
                font_size=dp(12.5),
                color=config.COLORS["text_muted"],
                font_name=font,
            )
            card.add_widget(meta)
            card.add_widget(user_lbl)
            card.add_widget(bot_lbl)

            def _fit(inst=None, val=None, c=card, m=meta, u=user_lbl, b=bot_lbl):
                c.height = m.height + u.height + b.height + dp(28)

            meta.bind(height=_fit)
            user_lbl.bind(height=_fit)
            bot_lbl.bind(height=_fit)
            _fit()
            self.list_container.add_widget(card)

    def _clear_all(self, *args) -> None:
        self.app.db.clear_history()
        self._refresh_intents()
        self._populate()
