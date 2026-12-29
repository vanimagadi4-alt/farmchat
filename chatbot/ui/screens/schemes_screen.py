"""Screen 6: Government Agricultural Schemes screen with verified official portal links."""

from __future__ import annotations

import webbrowser

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

import config
from backend.localization import tr
from ui.widgets import PrimaryButton, RoundedCard, TopHeader, WrappedLabel


class SchemesScreen(Screen):
    """Displays verified Indian and Karnataka agricultural government schemes."""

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
            title_text=tr("nav_schemes", lang),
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

        schemes = self.app.kb.get_schemes(lang=lang, query=query)
        if not schemes:
            self.list_container.add_widget(
                WrappedLabel(text=tr("no_data", lang), font_name=font, color=config.COLORS["text_muted"])
            )
            return

        for scheme in schemes:
            card = RoundedCard(
                orientation="vertical",
                size_hint_y=None,
                padding=[dp(12), dp(10), dp(12), dp(10)],
                spacing=dp(6),
            )
            title = WrappedLabel(
                text=scheme["name"],
                font_size=dp(15.5),
                bold=True,
                color=config.COLORS["primary"],
                font_name=font,
            )
            details = WrappedLabel(
                text=(
                    f"{tr('benefit', lang)}: {scheme['benefit']}\n\n"
                    f"{tr('eligibility', lang)}: {scheme['eligibility']}\n\n"
                    f"{tr('how_to_apply', lang)}: {scheme['how_to_apply']}"
                ),
                font_size=dp(13),
                font_name=font,
            )
            portal_btn = PrimaryButton(
                text=f"{tr('portal', lang)}: {scheme['portal']}",
                btn_color=list(config.COLORS["primary_mid"]),
                size_hint_y=None,
                height=dp(36),
                font_size=dp(11.5),
                font_name=font,
            )
            portal_btn.bind(on_release=lambda inst, url=scheme["portal"]: webbrowser.open(url))

            card.add_widget(title)
            card.add_widget(details)
            card.add_widget(portal_btn)

            def _fit(inst=None, val=None, c=card, t=title, d=details):
                c.height = t.height + d.height + dp(70)

            title.bind(height=_fit)
            details.bind(height=_fit)
            _fit()
            self.list_container.add_widget(card)
