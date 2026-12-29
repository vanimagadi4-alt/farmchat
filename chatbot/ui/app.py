"""Main Kivy Application orchestrating all 8 screens and backend services."""

from __future__ import annotations

from kivy.app import App
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, SlideTransition

import config
from backend.chatbot_engine import SmartFarmingChatbot
from backend.database import DatabaseManager
from backend.knowledge_base import KnowledgeBase
from backend.localization import find_multilingual_font
from backend.voice_service import VoiceService
from backend.weather_service import WeatherService
from ui.screens.chatbot_screen import ChatbotScreen
from ui.screens.crop_guidance_screen import CropGuidanceScreen
from ui.screens.disease_screen import DiseaseScreen
from ui.screens.history_screen import HistoryScreen
from ui.screens.home_screen import HomeScreen
from ui.screens.schemes_screen import SchemesScreen
from ui.screens.settings_screen import SettingsScreen
from ui.screens.weather_screen import WeatherScreen


class SmartFarmingApp(App):
    """Root Kivy App shared across desktop preview and Android APK builds."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = config.APP_TITLE
        self.db = DatabaseManager()
        self.chatbot = SmartFarmingChatbot(db=self.db)
        self.kb = KnowledgeBase()
        self.weather_service = WeatherService(
            api_key=self.db.get_preference("openweather_api_key", "") or ""
        )
        self.voice_service = VoiceService()
        self.lang = self.db.get_preference("language", config.DEFAULT_LANGUAGE) or "en"
        self.font_name = find_multilingual_font(self.lang)
        self.sm: ScreenManager | None = None

    def build(self):
        # Mobile-friendly portrait window size when running on Windows/Linux desktop
        Window.size = (430, 780)
        Window.clearcolor = config.COLORS["bg"]

        kv_path = config.BASE_DIR / "ui" / "smart_farming.kv"
        if kv_path.exists():
            Builder.load_file(str(kv_path))

        self.sm = ScreenManager(transition=SlideTransition(duration=0.18))
        self.sm.add_widget(HomeScreen(name="home", app=self))
        self.sm.add_widget(ChatbotScreen(name="chatbot", app=self))
        self.sm.add_widget(CropGuidanceScreen(name="crops", app=self))
        self.sm.add_widget(DiseaseScreen(name="diseases", app=self))
        self.sm.add_widget(WeatherScreen(name="weather", app=self))
        self.sm.add_widget(SchemesScreen(name="schemes", app=self))
        self.sm.add_widget(HistoryScreen(name="history", app=self))
        self.sm.add_widget(SettingsScreen(name="settings", app=self))

        self.sm.current = "home"
        return self.sm

    def navigate(self, screen_name: str, direction: str = "left") -> None:
        """Navigate cleanly to any named screen with slide animation."""
        if self.sm is None:
            return
        self.sm.transition.direction = direction
        target = self.sm.get_screen(screen_name)
        if hasattr(target, "refresh"):
            target.refresh()
        self.sm.current = screen_name

    def go_home(self, *args) -> None:
        self.navigate("home", direction="right")

    def set_language(self, lang_code: str) -> None:
        """Update language preference, reload font if needed, and refresh all screens."""
        if lang_code not in config.SUPPORTED_LANGUAGES:
            lang_code = "en"
        self.lang = lang_code
        self.font_name = find_multilingual_font(lang_code)
        self.db.set_preference("language", lang_code)
        if self.sm is not None:
            for screen in self.sm.screens:
                if hasattr(screen, "rebuild_ui"):
                    screen.rebuild_ui()
