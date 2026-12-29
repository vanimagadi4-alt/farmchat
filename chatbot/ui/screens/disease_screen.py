"""Screen 4: Plant Disease Information screen with expert consultation notice."""

from __future__ import annotations

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

import config
from backend.localization import tr
from ui.widgets import RoundedCard, TopHeader, WrappedLabel


class DiseaseScreen(Screen):
    """Displays common plant diseases, symptoms, prevention, and expert advice."""

    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.search_input: TextInput | None = None
        self.list_container: BoxLayout | None = None
        self.rebuild_ui()

    def refresh(self) -> None:
        self._populate(self.search_input.text if self.search_input else "")

    def rebuild_ui(self) -> None:
        self.clear_widgets()
        lang = self.app.lang
        font = self.app.font_name

        root = BoxLayout(orientation="vertical")
        header = TopHeader(
            title_text=tr("nav_diseases", lang),
            show_back=True,
            on_back=self.app.go_home,
            font_name=font,
        )
        header.back_btn.text = tr("back", lang)
        root.add_widget(header)

        search_row = BoxLayout(
            size_hint_y=None,
            height=dp(54),
            padding=[dp(12), dp(8), dp(12), dp(4)],
        )
        self.search_input = TextInput(hint_text=tr("search_hint", lang), font_size=dp(14), font_name=font)
        self.search_input.bind(text=lambda inst, val: self._populate(val))
        search_row.add_widget(self.search_input)
        root.add_widget(search_row)

        scroll = ScrollView(do_scroll_x=False)
        self.list_container = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            padding=[dp(12), dp(8), dp(12), dp(16)],
            spacing=dp(10),
        )
        self.list_container.bind(minimum_height=self.list_container.setter("height"))
        scroll.add_widget(self.list_container)
        root.add_widget(scroll)

        self.add_widget(root)
        self._populate("")

    def _populate(self, query: str) -> None:
        if self.list_container is None:
            return
        self.list_container.clear_widgets()
        lang = self.app.lang
        font = self.app.font_name

        # Highlighted expert consultation banner
        warn_card = RoundedCard(
            orientation="vertical",
            bg_color=(1.0, 0.96, 0.88, 1.0),
            border_color=list(config.COLORS["warning"]),
            radius_dp=12,
            size_hint_y=None,
            padding=[dp(12), dp(8), dp(12), dp(8)],
        )
        warn_lbl = WrappedLabel(
            text=tr("disclaimer", lang),
            font_size=dp(12.5),
            color=(0.45, 0.25, 0.0, 1.0),
            font_name=font,
        )
        warn_card.add_widget(warn_lbl)
        warn_lbl.bind(height=lambda *a: setattr(warn_card, "height", warn_lbl.height + dp(18)))
        warn_card.height = dp(52)
        self.list_container.add_widget(warn_card)

        diseases = self.app.kb.get_diseases(lang=lang, query=query)
        if not diseases:
            self.list_container.add_widget(
                WrappedLabel(text=tr("no_data", lang), font_name=font, color=config.COLORS["text_muted"])
            )
            return

        for dis in diseases:
            card = RoundedCard(
                orientation="vertical",
                size_hint_y=None,
                padding=[dp(12), dp(10), dp(12), dp(10)],
                spacing=dp(5),
            )
            title = WrappedLabel(
                text=f"{dis['name']}  ({dis['crop']})",
                font_size=dp(15),
                bold=True,
                color=config.COLORS["danger"],
                font_name=font,
            )
            body = WrappedLabel(
                text=(
                    f"{tr('symptoms', lang)}: {dis['symptoms']}\n\n"
                    f"{tr('prevention', lang)}: {dis['prevention']}\n\n"
                    f"{tr('expert_note', lang)}: {dis['expert_note']}"
                ),
                font_size=dp(13),
                font_name=font,
            )
            card.add_widget(title)
            card.add_widget(body)

            def _fit(inst=None, val=None, c=card, t=title, b=body):
                c.height = t.height + b.height + dp(28)

            title.bind(height=_fit)
            body.bind(height=_fit)
            _fit()
            self.list_container.add_widget(card)
