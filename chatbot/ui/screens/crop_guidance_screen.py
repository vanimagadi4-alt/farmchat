"""Screen 3: Crop Guidance & Soil Management Tips."""

from __future__ import annotations

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

import config
from backend.localization import tr
from ui.widgets import RoundedCard, TopHeader, WrappedLabel, make_section_title


class CropGuidanceScreen(Screen):
    """Searchable crop cultivation cards plus soil testing & improvement guide."""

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
            title_text=tr("nav_crops", lang),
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
        self.search_input = TextInput(
            hint_text=tr("search_hint", lang),
            font_size=dp(14),
            font_name=font,
        )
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

        crops = self.app.kb.get_crops(lang=lang, query=query)
        if not crops:
            self.list_container.add_widget(
                WrappedLabel(text=tr("no_data", lang), font_name=font, color=config.COLORS["text_muted"])
            )
        for crop in crops:
            card = RoundedCard(
                orientation="vertical",
                size_hint_y=None,
                padding=[dp(12), dp(10), dp(12), dp(10)],
                spacing=dp(4),
            )
            title = WrappedLabel(
                text=crop["name"],
                font_size=dp(16),
                bold=True,
                color=config.COLORS["primary"],
                font_name=font,
            )
            details = WrappedLabel(
                text=(
                    f"{tr('season', lang)}: {crop['season']}\n"
                    f"{tr('climate', lang)}: {crop['climate']}\n"
                    f"{tr('soil', lang)}: {crop['soil']}\n"
                    f"{tr('irrigation', lang)}: {crop['irrigation']}\n"
                    f"{tr('fertilizer', lang)}: {crop['fertilizer']}"
                ),
                font_size=dp(13),
                font_name=font,
            )
            card.add_widget(title)
            card.add_widget(details)

            def _fit(inst=None, val=None, c=card, t=title, d=details):
                c.height = t.height + d.height + dp(26)

            title.bind(height=_fit)
            details.bind(height=_fit)
            _fit()
            self.list_container.add_widget(card)

        # Soil management section right below crop cards
        self.list_container.add_widget(make_section_title(tr("soil_tips", lang), font_name=font))
        for sg in self.app.kb.get_soil_guides(lang=lang):
            card = RoundedCard(
                orientation="vertical",
                bg_color=list(config.COLORS["surface_alt"]),
                size_hint_y=None,
                padding=[dp(12), dp(10), dp(12), dp(10)],
                spacing=dp(4),
            )
            t_lbl = WrappedLabel(
                text=sg["title"],
                font_size=dp(14.5),
                bold=True,
                color=config.COLORS["primary"],
                font_name=font,
            )
            d_lbl = WrappedLabel(text=sg["details"], font_size=dp(12.5), font_name=font)
            card.add_widget(t_lbl)
            card.add_widget(d_lbl)

            def _fit_soil(inst=None, val=None, c=card, t=t_lbl, d=d_lbl):
                c.height = t.height + d.height + dp(26)

            t_lbl.bind(height=_fit_soil)
            d_lbl.bind(height=_fit_soil)
            _fit_soil()
            self.list_container.add_widget(card)
