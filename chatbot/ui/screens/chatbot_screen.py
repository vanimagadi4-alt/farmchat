"""Screen 2: AI Chatbot with message bubbles, quick chips, and optional voice input."""

from __future__ import annotations

import threading
from datetime import datetime

from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

import config
from backend.localization import tr
from ui.widgets import ChatBubble, PrimaryButton, TopHeader


class ChatbotScreen(Screen):
    """Interactive farming chatbot connected to the TF-IDF + Logistic Regression model."""

    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.chat_scroll: ScrollView | None = None
        self.chat_list: BoxLayout | None = None
        self.input_box: TextInput | None = None
        self.rebuild_ui()

    def refresh(self) -> None:
        self._load_messages()

    def rebuild_ui(self) -> None:
        self.clear_widgets()
        lang = self.app.lang
        font = self.app.font_name

        root = BoxLayout(orientation="vertical")
        header = TopHeader(
            title_text=tr("nav_chat", lang),
            show_back=True,
            on_back=self.app.go_home,
            font_name=font,
        )
        header.back_btn.text = tr("back", lang)
        root.add_widget(header)

        # Chat messages scroll area
        self.chat_scroll = ScrollView(do_scroll_x=False, size_hint=(1, 1))
        self.chat_list = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            padding=[dp(8), dp(10), dp(8), dp(10)],
            spacing=dp(6),
        )
        self.chat_list.bind(minimum_height=self.chat_list.setter("height"))
        self.chat_scroll.add_widget(self.chat_list)
        root.add_widget(self.chat_scroll)

        # Quick suggestion chips
        chips_scroll = ScrollView(
            do_scroll_y=False,
            do_scroll_x=True,
            size_hint_y=None,
            height=dp(44),
        )
        chips_row = BoxLayout(
            orientation="horizontal",
            size_hint_x=None,
            padding=[dp(8), dp(4), dp(8), dp(4)],
            spacing=dp(6),
        )
        chips_row.bind(minimum_width=chips_row.setter("width"))

        quick_prompts = [
            (tr("chip_rice", lang), "How to grow rice?"),
            (tr("chip_soil", lang), "How to test soil?"),
            (tr("chip_blight", lang), "Leaf blight prevention"),
            (tr("chip_pmkisan", lang), "Tell me about PM-KISAN scheme"),
            (tr("chip_weather", lang), "Weather forecast today"),
        ]
        for label, prompt in quick_prompts:
            chip = PrimaryButton(
                text=label,
                btn_color=list(config.COLORS["surface_alt"]),
                color=config.COLORS["primary"],
                size_hint=(None, 1),
                width=dp(106),
                font_size=dp(12),
                font_name=font,
                radius_dp=16,
            )
            chip.bind(on_release=lambda inst, p=prompt: self._send_message(p))
            chips_row.add_widget(chip)

        chips_scroll.add_widget(chips_row)
        root.add_widget(chips_scroll)

        # Input bar (Text + optional Mic + Send)
        input_bar = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(58),
            padding=[dp(8), dp(8), dp(8), dp(8)],
            spacing=dp(6),
        )
        self.input_box = TextInput(
            hint_text=tr("ask_hint", lang),
            font_size=dp(14),
            font_name=font,
            multiline=False,
            on_text_validate=lambda inst: self._send_message(inst.text),
        )
        mic_btn = PrimaryButton(
            text=tr("voice", lang),
            btn_color=list(config.COLORS["accent"]),
            color=config.COLORS["text_dark"],
            size_hint=(None, 1),
            width=dp(58),
            font_size=dp(12),
            font_name=font,
        )
        mic_btn.bind(on_release=self._on_voice_click)

        send_btn = PrimaryButton(
            text=tr("send", lang),
            btn_color=list(config.COLORS["primary_mid"]),
            size_hint=(None, 1),
            width=dp(78),
            font_size=dp(13),
            font_name=font,
        )
        send_btn.bind(on_release=lambda *a: self._send_message(self.input_box.text))

        input_bar.add_widget(self.input_box)
        input_bar.add_widget(mic_btn)
        input_bar.add_widget(send_btn)
        root.add_widget(input_bar)

        self.add_widget(root)
        self._load_messages()

    def _load_messages(self) -> None:
        if self.chat_list is None:
            return
        self.chat_list.clear_widgets()
        font = self.app.font_name
        history = self.app.db.get_recent_messages_chronological(limit=25)

        if not history:
            welcome = self.app.chatbot.get_response("hello", preferred_language=self.app.lang, save_to_db=False)
            self.chat_list.add_widget(
                ChatBubble(
                    text=welcome["bot_response"],
                    is_user=False,
                    meta_text="Smart Farming AI",
                    font_name=font,
                )
            )
            return

        for row in history:
            ts = row.get("timestamp", "")[11:16]
            self.chat_list.add_widget(
                ChatBubble(
                    text=row["user_message"],
                    is_user=True,
                    meta_text=ts,
                    font_name=font,
                )
            )
            conf_pct = float(row.get("confidence", 0.0)) * 100
            meta = f"{row['intent']} ({conf_pct:.0f}%)  •  {ts}"
            self.chat_list.add_widget(
                ChatBubble(
                    text=row["bot_response"],
                    is_user=False,
                    meta_text=meta,
                    font_name=font,
                )
            )
        Clock.schedule_once(self._scroll_to_bottom, 0.1)

    def _send_message(self, raw_text: str) -> None:
        text = (raw_text or "").strip()
        if not text:
            return
        if self.input_box is not None:
            self.input_box.text = ""

        font = self.app.font_name
        now_time = datetime.now().strftime("%H:%M")

        if self.chat_list is not None:
            self.chat_list.add_widget(
                ChatBubble(text=text, is_user=True, meta_text=now_time, font_name=font)
            )

        result = self.app.chatbot.get_response(
            text, preferred_language=self.app.lang, save_to_db=True
        )
        conf_pct = result["confidence"] * 100
        meta = f"{result['intent']} ({conf_pct:.0f}%)  •  {now_time}"

        if self.chat_list is not None:
            self.chat_list.add_widget(
                ChatBubble(
                    text=result["bot_response"],
                    is_user=False,
                    meta_text=meta,
                    font_name=font,
                )
            )
        Clock.schedule_once(self._scroll_to_bottom, 0.08)

    def _on_voice_click(self, *args) -> None:
        if not self.app.voice_service.is_available():
            if self.chat_list is not None:
                self.chat_list.add_widget(
                    ChatBubble(
                        text=(
                            "Voice input is optional and requires SpeechRecognition + PyAudio. "
                            "You can install them later or type your question below."
                        ),
                        is_user=False,
                        meta_text="Voice Service",
                        font_name=self.app.font_name,
                    )
                )
                Clock.schedule_once(self._scroll_to_bottom, 0.08)
            return

        def _worker():
            ok, payload = self.app.voice_service.listen_once(self.app.lang)
            if ok:
                Clock.schedule_once(lambda dt: self._send_message(payload))
            else:
                Clock.schedule_once(
                    lambda dt: self.chat_list.add_widget(
                        ChatBubble(
                            text=payload,
                            is_user=False,
                            meta_text="Voice Service",
                            font_name=self.app.font_name,
                        )
                    )
                )

        threading.Thread(target=_worker, daemon=True).start()

    def _scroll_to_bottom(self, *args) -> None:
        if self.chat_scroll is not None:
            self.chat_scroll.scroll_y = 0
