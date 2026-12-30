"""Weather API integration using OpenWeatherMap with smart farming advisories.

If no API key is configured (or if offline), the service returns a clearly labeled
demo/offline forecast so the app remains completely functional for college demos.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, List

import requests

import config


def generate_farming_advice(
    temp_c: float, humidity: int, condition: str, rain_mm: float = 0.0, wind_kmh: float = 0.0
) -> List[str]:
    """Convert weather parameters into practical, farmer-friendly advice."""
    tips: List[str] = []
    cond_low = condition.lower()

    if rain_mm >= 5 or "rain" in cond_low or "storm" in cond_low or "drizzle" in cond_low:
        tips.append("Rain expected: postpone pesticide/fertilizer spraying and ensure field drainage.")
        tips.append("Protect harvested grain and dry fodder under waterproof cover.")
    elif humidity >= 80:
        tips.append("High humidity: monitor crops closely for fungal diseases like blight or mildew.")

    if temp_c >= 35:
        tips.append("High heat: irrigate early morning or evening and apply mulch to retain moisture.")
    elif temp_c <= 12:
        tips.append("Cool weather: safeguard tender vegetable seedlings against cold stress.")

    if wind_kmh >= 20:
        tips.append("Strong winds: avoid foliar spraying and stake tall crops (tomato, banana, sugarcane).")

    if not tips:
        tips.append("Favorable weather for regular field work, weeding, weeding/soil prep, and drip irrigation.")
        tips.append("Water crops in the morning or evening to minimize evaporation loss.")

    return tips


class WeatherService:
    """Fetches current weather and short-term forecast from OpenWeatherMap."""

    def __init__(self, api_key: str = "") -> None:
        self.api_key = (api_key or config.OPENWEATHER_API_KEY).strip()

    def get_weather(self, city: str = config.DEFAULT_CITY, api_key: str | None = None) -> Dict[str, Any]:
        city_name = (city or config.DEFAULT_CITY).strip() or config.DEFAULT_CITY
        key = (api_key if api_key is not None else self.api_key).strip()

        if not key:
            return self._demo_weather(city_name, reason="No API key configured")

        try:
            current_resp = requests.get(
                config.OPENWEATHER_CURRENT_URL,
                params={"q": city_name, "appid": key, "units": "metric"},
                timeout=config.WEATHER_TIMEOUT_SECONDS,
            )
            current_resp.raise_for_status()
            cur = current_resp.json()

            temp_c = float(cur["main"]["temp"])
            feels_like = float(cur["main"]["feels_like"])
            humidity = int(cur["main"]["humidity"])
            wind_kmh = round(float(cur.get("wind", {}).get("speed", 0.0)) * 3.6, 1)
            condition = str(cur["weather"][0]["description"]).title()
            rain_mm = float(cur.get("rain", {}).get("1h", 0.0))

            forecast_list = self._fetch_forecast(city_name, key)
            advice = generate_farming_advice(temp_c, humidity, condition, rain_mm, wind_kmh)
            for day in forecast_list:
                if day["rain_mm"] >= 5:
                    advice.append(
                        f"Rain forecast for {day['date']}: about {day['rain_mm']} mm; "
                        "plan field drainage and postpone spraying."
                    )
                elif day["rain_probability"] >= 0.6:
                    chance = round(day["rain_probability"] * 100)
                    advice.append(
                        f"Rain is possible on {day['date']} (up to {chance}% chance); "
                        "check local conditions before spraying."
                    )

            return {
                "city": cur.get("name", city_name),
                "country": cur.get("sys", {}).get("country", ""),
                "temp_c": round(temp_c, 1),
                "feels_like_c": round(feels_like, 1),
                "humidity": humidity,
                "wind_kmh": wind_kmh,
                "rain_mm": rain_mm,
                "condition": condition,
                "forecast": forecast_list,
                "advice": advice,
                "is_demo": False,
                "source_note": "Live OpenWeatherMap data",
                "fetched_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            }
        except requests.RequestException as exc:
            return self._demo_weather(city_name, reason=f"API unreachable ({type(exc).__name__})")
        except (KeyError, ValueError, TypeError):
            return self._demo_weather(city_name, reason="Unexpected API response format")

    @staticmethod
    def _fetch_forecast(city_name: str, api_key: str) -> List[Dict[str, Any]]:
        try:
            resp = requests.get(
                config.OPENWEATHER_FORECAST_URL,
                params={"q": city_name, "appid": api_key, "units": "metric"},
                timeout=config.WEATHER_TIMEOUT_SECONDS,
            )
            resp.raise_for_status()
            data = resp.json()
            # Pick one reading around midday per day (up to 5 days)
            daily: Dict[str, Dict[str, Any]] = {}
            for item in data.get("list", []):
                dt_txt = item.get("dt_txt", "")
                date_part = dt_txt.split(" ")[0]
                if not date_part:
                    continue
                day = daily.setdefault(
                    date_part,
                    {
                        "date": date_part,
                        "rain_mm": 0.0,
                        "rain_probability": 0.0,
                    },
                )
                day["rain_mm"] += float(item.get("rain", {}).get("3h", 0.0))
                day["rain_probability"] = max(
                    day["rain_probability"], float(item.get("pop", 0.0))
                )
                if "temp_c" not in day or "12:00:00" in dt_txt:
                    day.update(
                        {
                            "temp_c": round(float(item["main"]["temp"]), 1),
                            "humidity": int(item["main"]["humidity"]),
                            "condition": str(item["weather"][0]["description"]).title(),
                        }
                    )
            return [
                {
                    **day,
                    "rain_mm": round(day["rain_mm"], 1),
                    "rain_probability": round(day["rain_probability"], 2),
                }
                for day in daily.values()
            ][:5]
        except Exception:
            return []

    @staticmethod
    def _demo_weather(city_name: str, reason: str = "") -> Dict[str, Any]:
        """Return realistic illustrative forecast clearly marked as demo/offline."""
        city_presets = {
            "bengaluru": (26.5, 62, "Partly Cloudy", 11.2, 0.0),
            "mysuru": (28.0, 58, "Mostly Sunny", 9.8, 0.0),
            "hubballi": (31.4, 48, "Warm & Clear", 14.5, 0.0),
            "delhi": (29.2, 54, "Hazy Sunshine", 10.4, 0.0),
            "mumbai": (30.5, 78, "Light Rain Showers", 16.0, 3.2),
            "pune": (27.8, 60, "Pleasant Breeze", 12.6, 0.0),
            "hyderabad": (32.0, 46, "Sunny", 13.0, 0.0),
            "chennai": (33.1, 72, "Humid & Partly Cloudy", 15.2, 0.5),
        }
        temp_c, humidity, condition, wind_kmh, rain_mm = city_presets.get(
            city_name.strip().lower(), (27.5, 60, "Partly Cloudy", 11.0, 0.0)
        )

        today = datetime.now()
        offsets = [(0, condition), (1, "Scattered Clouds"), (2, "Light Rain"), (3, "Sunny"), (4, "Partly Cloudy")]
        forecast = []
        for idx, (delta, cond) in enumerate(offsets):
            day = today + timedelta(days=delta)
            forecast.append(
                {
                    "date": day.strftime("%Y-%m-%d"),
                    "temp_c": round(temp_c + (idx % 3 - 1) * 1.1, 1),
                    "humidity": max(35, min(90, humidity + (idx % 2) * 6 - 2)),
                    "condition": cond,
                    "rain_mm": 0.0,
                    "rain_probability": 0.0,
                }
            )

        advice = generate_farming_advice(temp_c, humidity, condition, rain_mm, wind_kmh)
        note = "Demo/Offline Forecast"
        if reason:
            note += f" - {reason}"

        return {
            "city": city_name.title(),
            "country": "IN",
            "temp_c": temp_c,
            "feels_like_c": round(temp_c + 1.2, 1),
            "humidity": humidity,
            "wind_kmh": wind_kmh,
            "rain_mm": rain_mm,
            "condition": condition,
            "forecast": forecast,
            "advice": advice,
            "is_demo": True,
            "source_note": note,
            "fetched_at": today.strftime("%Y-%m-%d %H:%M"),
        }
