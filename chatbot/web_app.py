"""Localhost web interface for the Smart Farming Assistant."""

from __future__ import annotations

import json
import mimetypes
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.chatbot_engine import SmartFarmingChatbot
from backend.database import DatabaseManager
from backend.knowledge_base import KnowledgeBase
from backend.weather_service import WeatherService


DB = DatabaseManager()
CHATBOT = SmartFarmingChatbot(db=DB)
KNOWLEDGE = KnowledgeBase()
WEATHER = WeatherService(api_key=DB.get_preference("openweather_api_key", "") or "")
WEB_DIR = ROOT_DIR / "ui" / "web"


class FarmChatHandler(BaseHTTPRequestHandler):
    server_version = "FarmChatServer/1.0"

    def _json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if not length:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/history":
            limit = int(parse_qs(parsed.query).get("limit", ["100"])[0])
            self._json(200, {"items": DB.get_history(limit=limit)})
            return
        if path == "/api/crops":
            query = parse_qs(parsed.query).get("q", [""])[0]
            lang = parse_qs(parsed.query).get("lang", ["en"])[0]
            self._json(200, {"items": KNOWLEDGE.get_crops(lang, query)})
            return
        if path == "/api/diseases":
            query = parse_qs(parsed.query).get("q", [""])[0]
            lang = parse_qs(parsed.query).get("lang", ["en"])[0]
            self._json(200, {"items": KNOWLEDGE.get_diseases(lang, query)})
            return
        if path == "/api/schemes":
            query = parse_qs(parsed.query).get("q", [""])[0]
            lang = parse_qs(parsed.query).get("lang", ["en"])[0]
            self._json(200, {"items": KNOWLEDGE.get_schemes(lang, query)})
            return
        if path == "/api/weather":
            params = parse_qs(parsed.query)
            city = params.get("city", ["Bengaluru"])[0]
            api_key = DB.get_preference("openweather_api_key", "") or ""
            self._json(200, WEATHER.get_weather(city=city, api_key=api_key))
            return

        relative = "index.html" if path == "/" else path.lstrip("/")
        file_path = (WEB_DIR / relative).resolve()
        if WEB_DIR.resolve() not in file_path.parents and file_path != WEB_DIR.resolve():
            self.send_error(404)
            return
        if not file_path.is_file():
            self.send_error(404)
            return
        content = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(str(file_path))[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            payload = self._read_json()
            if parsed.path == "/api/chat":
                lang = str(payload.get("lang", "en"))
                message = str(payload.get("message", "")).strip()
                result = CHATBOT.get_response(message, preferred_language=lang, save_to_db=True)
                self._json(200, result)
                return
            if parsed.path == "/api/preferences":
                if "city" in payload:
                    DB.set_preference("city", str(payload["city"]))
                if "language" in payload:
                    DB.set_preference("language", str(payload["language"]))
                if "openweather_api_key" in payload:
                    key = str(payload["openweather_api_key"]).strip()
                    DB.set_preference("openweather_api_key", key)
                    WEATHER.api_key = key
                self._json(200, {"ok": True})
                return
            if parsed.path == "/api/history/clear":
                self._json(200, {"deleted": DB.clear_history()})
                return
            self._json(404, {"error": "Unknown API endpoint"})
        except json.JSONDecodeError:
            self._json(400, {"error": "Invalid JSON"})
        except Exception as exc:
            self._json(500, {"error": str(exc)})

    def log_message(self, format: str, *args) -> None:
        return


def run(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = ThreadingHTTPServer((host, port), FarmChatHandler)
    print(f"Smart Farming Assistant running at http://localhost:{port}")
    server.serve_forever()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    run(port=port)
