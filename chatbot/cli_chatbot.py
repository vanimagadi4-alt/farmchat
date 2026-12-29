"""Simple terminal (CLI) mode for testing the AI Chatbot without Kivy GUI.

Great for beginners verifying the ML model & SQLite database step by step!

Run from project root:
    python cli_chatbot.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.chatbot_engine import SmartFarmingChatbot
from backend.database import DatabaseManager


def main() -> None:
    db = DatabaseManager()
    bot = SmartFarmingChatbot(db=db)

    print("=" * 64)
    print("   Smart Farming Assistant Chatbot (Terminal / CLI Mode)")
    print("   Supports English, ಕನ್ನಡ (Kannada), and हिंदी (Hindi)")
    print("   Type 'exit' or 'quit' to close.")
    print("=" * 64)

    while True:
        try:
            user_text = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBot: Goodbye! Happy farming!")
            break

        if user_text.lower() in {"exit", "quit", "bye"}:
            reply = bot.get_response(user_text, save_to_db=True)
            print(f"Bot ({reply['intent']}): {reply['bot_response']}")
            break

        result = bot.get_response(user_text, save_to_db=True)
        conf_pct = result["confidence"] * 100
        print(f"Bot [{result['intent']} | {conf_pct:.1f}%]:\n{result['bot_response']}")


if __name__ == "__main__":
    main()
