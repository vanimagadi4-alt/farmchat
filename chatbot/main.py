"""Entry point for the Smart Farming Assistant Chatbot Kivy Mobile App.

Run from project root:
    python main.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Ensure project root is always on sys.path (desktop & Android)
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

os.environ.setdefault("KIVY_NO_ARGS", "1")

from ui.app import SmartFarmingApp  # noqa: E402


if __name__ == "__main__":
    SmartFarmingApp().run()
