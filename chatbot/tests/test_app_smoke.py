"""Headless smoke test verifying the Kivy SmartFarmingApp builds all 8 screens cleanly."""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("KIVY_NO_ARGS", "1")
os.environ.setdefault("KIVY_LOG_LEVEL", "warning")

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    from ui.app import SmartFarmingApp
except ImportError as exc:
    pytest.skip(f"Kivy runtime blocked or unavailable in this environment: {exc}", allow_module_level=True)


def test_all_eight_screens_initialize_and_switch_languages():
    app = SmartFarmingApp()
    sm = app.build()
    expected = {"home", "chatbot", "crops", "diseases", "weather", "schemes", "history", "settings"}
    assert expected.issubset(set(sm.screen_names))

    # Exercise navigation & multilingual rebuilds
    for name in expected:
        app.navigate(name)
        assert sm.current == name

    app.set_language("kn")
    assert app.lang == "kn"
    app.set_language("hi")
    assert app.lang == "hi"
    app.set_language("en")
    assert app.lang == "en"
