"""Tests for WeatherService, KnowledgeBase, Localization, and VoiceService."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.knowledge_base import KnowledgeBase
from backend.localization import find_multilingual_font, tr
from backend.voice_service import VoiceService
from backend.weather_service import WeatherService, generate_farming_advice


def test_weather_demo_and_farming_advice():
    ws = WeatherService(api_key="")
    data = ws.get_weather("Bengaluru")
    assert data["is_demo"] is True
    assert data["city"] == "Bengaluru"
    assert len(data["forecast"]) == 5
    assert len(data["advice"]) >= 1

    rain_tips = generate_farming_advice(26.0, 88, "Heavy Rain", rain_mm=12.0, wind_kmh=25.0)
    assert any("Rain" in t for t in rain_tips)
    assert any("wind" in t.lower() for t in rain_tips)


def test_live_weather_includes_forecast_rain_and_advisory(monkeypatch):
    class FakeResponse:
        def __init__(self, payload):
            self.payload = payload

        def raise_for_status(self):
            pass

        def json(self):
            return self.payload

    responses = iter(
        [
            FakeResponse(
                {
                    "main": {"temp": 25, "feels_like": 26, "humidity": 70},
                    "wind": {"speed": 2},
                    "weather": [{"description": "cloudy"}],
                    "name": "Bengaluru",
                    "sys": {"country": "IN"},
                }
            ),
            FakeResponse(
                {
                    "list": [
                        {
                            "dt_txt": "2025-06-01 09:00:00",
                            "main": {"temp": 24, "humidity": 75},
                            "weather": [{"description": "light rain"}],
                            "rain": {"3h": 3.5},
                            "pop": 0.7,
                        },
                        {
                            "dt_txt": "2025-06-01 12:00:00",
                            "main": {"temp": 23, "humidity": 80},
                            "weather": [{"description": "rain"}],
                            "rain": {"3h": 4.0},
                            "pop": 0.8,
                        },
                    ]
                }
            ),
        ]
    )
    monkeypatch.setattr("backend.weather_service.requests.get", lambda *args, **kwargs: next(responses))

    data = WeatherService(api_key="test-key").get_weather("Bengaluru")

    assert data["is_demo"] is False
    assert data["forecast"][0]["rain_mm"] == 7.5
    assert data["forecast"][0]["rain_probability"] == 0.8
    assert any("Rain forecast for 2025-06-01" in tip for tip in data["advice"])


def test_knowledge_base_multilingual_and_search():
    kb = KnowledgeBase()
    assert len(kb.get_crops("en")) >= 10
    assert len(kb.get_diseases("kn")) >= 6
    assert len(kb.get_schemes("hi")) >= 7

    rice_hits = kb.get_crops("en", query="rice")
    assert any(c["id"] == "rice" for c in rice_hits)

    pmkisan_hits = kb.get_schemes("en", query="pm-kisan")
    assert len(pmkisan_hits) == 1
    assert "pmkisan.gov.in" in pmkisan_hits[0]["portal"]


def test_localization_and_font_detection():
    assert tr("nav_chat", "en") == "Chatbot"
    assert tr("nav_chat", "kn") == "ಚಾಟ್‌ಬಾಟ್"
    assert tr("nav_chat", "hi") == "चैटबॉट"
    assert find_multilingual_font("kn")


def test_voice_service_graceful():
    vs = VoiceService()
    available = vs.is_available()
    assert isinstance(available, bool)
    if not available:
        ok, msg = vs.listen_once("en")
        assert ok is False
        assert "optional" in msg.lower()
