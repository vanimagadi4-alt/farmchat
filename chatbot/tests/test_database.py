"""Tests for SQLite DatabaseManager CRUD, filtering, timestamps, and preferences."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.database import DatabaseManager


def test_database_chat_history_crud(tmp_path: Path):
    db = DatabaseManager(tmp_path / "test.db")
    assert db.get_message_count() == 0

    id1 = db.save_message("Hello", "Namaste!", "greeting", 0.92, "en")
    id2 = db.save_message("How to grow rice?", "Rice guide...", "crop_rice", 0.88, "en")
    assert id1 > 0 and id2 > id1
    assert db.get_message_count() == 2

    rows = db.get_history(search_query="rice")
    assert len(rows) == 1
    assert rows[0]["intent"] == "crop_rice"
    assert rows[0]["timestamp"]

    filtered = db.get_history(intent_filter="greeting")
    assert len(filtered) == 1

    assert db.get_distinct_intents() == ["crop_rice", "greeting"]
    assert db.delete_message(id1) is True
    assert db.get_message_count() == 1

    cleared = db.clear_history()
    assert cleared == 1
    assert db.get_message_count() == 0


def test_database_preferences(tmp_path: Path):
    db = DatabaseManager(tmp_path / "prefs.db")
    assert db.get_preference("language") == "en"
    db.set_preference("language", "kn")
    db.set_preference("city", "Mysuru")
    assert db.get_preference("language") == "kn"
    assert db.get_preference("city") == "Mysuru"
    assert db.get_preference("nonexistent", "fallback") == "fallback"
