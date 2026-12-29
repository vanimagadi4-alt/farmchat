"""Tests for SmartFarmingChatbot end-to-end predictions, multilingual replies, and fallback."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.chatbot_engine import SmartFarmingChatbot
from backend.database import DatabaseManager


def test_chatbot_english_intents(tmp_path: Path):
    db = DatabaseManager(tmp_path / "chat.db")
    bot = SmartFarmingChatbot(db=db)

    r_greet = bot.get_response("Hello good morning")
    assert r_greet["intent"] == "greeting"
    assert "Smart Farming" in r_greet["bot_response"]

    r_rice = bot.get_response("How to grow rice?")
    assert r_rice["intent"] == "crop_rice"
    assert "Kharif" in r_rice["bot_response"]

    r_pmkisan = bot.get_response("Tell me about PM Kisan 6000 scheme")
    assert r_pmkisan["intent"] == "scheme_pm_kisan"
    assert "pmkisan.gov.in" in r_pmkisan["bot_response"]

    r_blight = bot.get_response("Tomato leaves brown spots blight")
    assert r_blight["intent"] == "disease_blight"
    assert "KVK" in r_blight["bot_response"]

    assert db.get_message_count() == 4


def test_chatbot_kannada_and_hindi(tmp_path: Path):
    db = DatabaseManager(tmp_path / "multi.db")
    bot = SmartFarmingChatbot(db=db)

    kn_res = bot.get_response("ಭತ್ತ ಬೆಳೆಯುವುದು ಹೇಗೆ?")
    assert kn_res["intent"] == "crop_rice"
    assert kn_res["language"] == "kn"

    hi_res = bot.get_response("धान की खेती कैसे करें?")
    assert hi_res["intent"] == "crop_rice"
    assert hi_res["language"] == "hi"


def test_chatbot_empty_and_unknown_queries(tmp_path: Path):
    db = DatabaseManager(tmp_path / "edge.db")
    bot = SmartFarmingChatbot(db=db)

    empty_res = bot.get_response("   ")
    assert empty_res["intent"] == "empty"

    unknown_res = bot.get_response("asdfghjkl qwertyuiop zxcvbnm 12345")
    assert unknown_res["intent"] == "unknown"
    assert "help" in unknown_res["bot_response"].lower()
