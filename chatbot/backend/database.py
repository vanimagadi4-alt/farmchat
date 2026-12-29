"""SQLite database manager for Smart Farming Assistant Chatbot.

Stores:
- chat_history: user messages, bot replies, detected intent, confidence, language, timestamp
- user_preferences: selected language, default city, optional OpenWeather API key, etc.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterator, List, Optional

import config


class DatabaseManager:
    """Thread-safe lightweight SQLite wrapper with automatic schema creation."""

    def __init__(self, db_path: Path | str = config.DATABASE_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), timeout=10)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_db(self) -> None:
        """Create required tables and default preferences if they do not exist."""
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_message TEXT NOT NULL,
                    bot_response TEXT NOT NULL,
                    intent TEXT NOT NULL,
                    confidence REAL DEFAULT 0.0,
                    language TEXT DEFAULT 'en',
                    timestamp TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS user_preferences (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            # Helpful index for fast history search/filtering
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_chat_timestamp ON chat_history(timestamp DESC)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_chat_intent ON chat_history(intent)"
            )

        # Seed default preferences only if missing
        defaults = {
            "language": config.DEFAULT_LANGUAGE,
            "city": config.DEFAULT_CITY,
            "openweather_api_key": config.OPENWEATHER_API_KEY,
            "voice_enabled": "false",
        }
        for key, value in defaults.items():
            if self.get_preference(key) is None:
                self.set_preference(key, value)

    # ------------------------------------------------------------------
    # Chat History CRUD
    # ------------------------------------------------------------------
    def save_message(
        self,
        user_message: str,
        bot_response: str,
        intent: str,
        confidence: float = 0.0,
        language: str = "en",
        timestamp: Optional[str] = None,
    ) -> int:
        """Insert a chat interaction and return its row ID."""
        ts = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO chat_history
                    (user_message, bot_response, intent, confidence, language, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (user_message, bot_response, intent, float(confidence), language, ts),
            )
            return int(cur.lastrowid)

    def get_history(
        self,
        limit: int = 100,
        search_query: str = "",
        intent_filter: str = "",
    ) -> List[Dict]:
        """Return chat history ordered newest-first with optional search & intent filters."""
        clauses: List[str] = []
        params: List = []

        if search_query and search_query.strip():
            like = f"%{search_query.strip()}%"
            clauses.append("(user_message LIKE ? OR bot_response LIKE ? OR intent LIKE ?)")
            params.extend([like, like, like])

        if intent_filter and intent_filter.strip() and intent_filter.lower() != "all":
            clauses.append("intent = ?")
            params.append(intent_filter.strip())

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"""
            SELECT id, user_message, bot_response, intent, confidence, language, timestamp
            FROM chat_history
            {where_sql}
            ORDER BY id DESC
            LIMIT ?
        """
        params.append(int(limit))

        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
            return [dict(row) for row in rows]

    def get_recent_messages_chronological(self, limit: int = 30) -> List[Dict]:
        """Return the latest messages in oldest-to-newest order for the chat screen."""
        rows = self.get_history(limit=limit)
        rows.reverse()
        return rows

    def get_distinct_intents(self) -> List[str]:
        """Return sorted distinct intent names currently stored in history."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT DISTINCT intent FROM chat_history ORDER BY intent ASC"
            ).fetchall()
            return [row["intent"] for row in rows]

    def get_message_count(self) -> int:
        """Return total number of saved chat turns."""
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM chat_history").fetchone()
            return int(row["cnt"]) if row else 0

    def delete_message(self, message_id: int) -> bool:
        """Delete a single chat record by ID."""
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM chat_history WHERE id = ?", (int(message_id),))
            return cur.rowcount > 0

    def clear_history(self) -> int:
        """Delete all saved chat records and return how many were removed."""
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM chat_history")
            return cur.rowcount

    # ------------------------------------------------------------------
    # User Preferences CRUD
    # ------------------------------------------------------------------
    def set_preference(self, key: str, value: str) -> None:
        """Insert or update a user preference."""
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO user_preferences (key, value, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET
                    value = excluded.value,
                    updated_at = excluded.updated_at
                """,
                (str(key), str(value), ts),
            )

    def get_preference(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Retrieve a preference value or return default if not present."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT value FROM user_preferences WHERE key = ?",
                (str(key),),
            ).fetchone()
            return row["value"] if row else default

    def get_all_preferences(self) -> Dict[str, str]:
        """Return all saved preferences as a plain dict."""
        with self._connect() as conn:
            rows = conn.execute("SELECT key, value FROM user_preferences").fetchall()
            return {row["key"]: row["value"] for row in rows}
