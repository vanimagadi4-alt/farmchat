"""Multilingual UI localization (English, Kannada, Hindi) and Indic font loader."""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import config

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en": {
        "app_title": "Smart Farming Assistant",
        "subtitle": "Your AI Agriculture Companion",
        "greeting_banner": "Namaste Farmer Friend!",
        "home_intro": "Get crop advice, soil tips, disease info, weather alerts & govt schemes.",
        "nav_home": "Home",
        "nav_chat": "Chatbot",
        "nav_crops": "Crops",
        "nav_diseases": "Diseases",
        "nav_weather": "Weather",
        "nav_schemes": "Schemes",
        "nav_history": "History",
        "nav_settings": "Settings",
        "back": "< Back",
        "search_hint": "Search...",
        "ask_hint": "Ask about crops, soil, diseases, schemes...",
        "send": "Send",
        "voice": "Mic",
        "clear": "Clear All",
        "refresh": "Refresh",
        "save": "Save Settings",
        "saved_msg": "Settings saved successfully!",
        "no_data": "No matching records found.",
        "no_history": "No conversations saved yet. Start chatting in the Chatbot screen!",
        "weather_city_hint": "Enter city name (e.g., Bengaluru, Mysuru, Delhi)",
        "fetch_weather": "Get Weather",
        "farming_advice": "Farming Weather Advisory",
        "forecast_5day": "Forecast Overview",
        "demo_mode_note": "Demo/Offline Mode (add OpenWeatherMap API key in Settings for live data)",
        "live_mode_note": "Live OpenWeatherMap Data",
        "season": "Season",
        "climate": "Climate",
        "soil": "Soil",
        "irrigation": "Irrigation",
        "fertilizer": "Fertilizer",
        "symptoms": "Symptoms",
        "prevention": "Prevention",
        "expert_note": "Expert Advice",
        "benefit": "Benefit",
        "eligibility": "Eligibility",
        "how_to_apply": "How to Apply",
        "portal": "Official Portal",
        "select_language": "Select App Language",
        "default_city": "Default Weather City",
        "api_key_label": "OpenWeatherMap API Key (optional)",
        "model_info": "AI Model Status",
        "total_chats": "Saved Chats",
        "quick_actions": "Quick Actions",
        "soil_tips": "Soil Management Tips",
        "chip_rice": "Grow Rice",
        "chip_soil": "Soil Testing",
        "chip_blight": "Leaf Blight",
        "chip_pmkisan": "PM-KISAN",
        "chip_weather": "Weather",
        "stat_intents": "Intents",
        "stat_accuracy": "Model Accuracy",
        "disclaimer": "General guidance only. Consult your local KVK / Agriculture Officer for diagnosis & latest scheme rules.",
    },
    "kn": {
        "app_title": "ಸ್ಮಾರ್ಟ್ ಫಾರ್ಮಿಂಗ್ ಅಸಿಸ್ಟೆಂಟ್",
        "subtitle": "ನಿಮ್ಮ AI ಕೃಷಿ ಸಹಾಯಕ",
        "greeting_banner": "ನಮಸ್ಕಾರ ರೈತ ಮಿತ್ರ!",
        "home_intro": "ಬೆಳೆ ಸಲಹೆ, ಮಣ್ಣು ಮಾಹಿತಿ, ರೋಗ ತಡೆಗಟ್ಟುವಿಕೆ, ಹವಾಮಾನ ಮತ್ತು ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು.",
        "nav_home": "ಮುಖಪುಟ",
        "nav_chat": "ಚಾಟ್‌ಬಾಟ್",
        "nav_crops": "ಬೆಳೆಗಳು",
        "nav_diseases": "ರೋಗಗಳು",
        "nav_weather": "ಹವಾಮಾನ",
        "nav_schemes": "ಯೋಜನೆಗಳು",
        "nav_history": "ಇತಿಹಾಸ",
        "nav_settings": "ಸೆಟ್ಟಿಂಗ್ಸ್",
        "back": "< ಹಿಂದೆ",
        "search_hint": "ಹುಡುಕಿ...",
        "ask_hint": "ಬೆಳೆ, ಮಣ್ಣು, ರೋಗ, ಯೋಜನೆಗಳ ಬಗ್ಗೆ ಕೇಳಿ...",
        "send": "ಕಳುಹಿಸಿ",
        "voice": "ಮೈಕ್",
        "clear": "ಅಳಿಸಿ",
        "refresh": "ನವೀಕರಿಸಿ",
        "save": "ಉಳಿಸಿ",
        "saved_msg": "ಸೆಟ್ಟಿಂಗ್ಸ್ ಉಳಿಸಲಾಗಿದೆ!",
        "no_data": "ಯಾವುದೇ ಮಾಹಿತಿ ಸಿಗಲಿಲ್ಲ.",
        "no_history": "ಯಾವುದೇ ಸಂಭಾಷಣೆ ಉಳಿದಿಲ್ಲ. ಚಾಟ್‌ಬಾಟ್ ತೆರೆಯಿರಿ!",
        "weather_city_hint": "ಊರಿನ ಹೆಸರು ನಮೂದಿಸಿ (ಉದಾ: Bengaluru, Mysuru)",
        "fetch_weather": "ಹವಾಮಾನ ನೋಡಿ",
        "farming_advice": "ಕೃಷಿ ಹವಾಮಾನ ಸಲಹೆ",
        "forecast_5day": "ಮುನ್ಸೂಚನೆ",
        "demo_mode_note": "ಡೆಮೊ/ಆಫ್‌ಲೈನ್ ಮೋಡ್ (ಲೈವ್ ಡೇಟಾಗಾಗಿ ಸೆಟ್ಟಿಂಗ್ಸ್‌ನಲ್ಲಿ API ಕೀ ಹಾಕಿ)",
        "live_mode_note": "ಲೈವ್ OpenWeatherMap ಡೇಟಾ",
        "season": "ಹಂಗಾಮು",
        "climate": "ಹವಾಮಾನ",
        "soil": "ಮಣ್ಣು",
        "irrigation": "ನೀರಾವರಿ",
        "fertilizer": "ಗೊಬ್ಬರ",
        "symptoms": "ಲಕ್ಷಣಗಳು",
        "prevention": "ತಡೆಗಟ್ಟುವಿಕೆ",
        "expert_note": "ತಜ್ಞರ ಸಲಹೆ",
        "benefit": "ಸೌಲಭ್ಯ",
        "eligibility": "ಅರ್ಹತೆ",
        "how_to_apply": "ಅರ್ಜಿ ವಿಧಾನ",
        "portal": "ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್",
        "select_language": "ಭಾಷೆ ಆಯ್ಕೆಮಾಡಿ",
        "default_city": "ಡೀಫಾಲ್ಟ್ ಊರು",
        "api_key_label": "OpenWeatherMap API ಕೀ (ಐಚ್ಛಿಕ)",
        "model_info": "AI ಮಾದರಿ ಸ್ಥಿತಿ",
        "total_chats": "ಉಳಿದ ಚಾಟ್‌ಗಳು",
        "quick_actions": "ತ್ವರಿತ ಸೇವೆಗಳು",
        "soil_tips": "ಮಣ್ಣಿನ ನಿರ್ವಹಣೆ ಸಲಹೆಗಳು",
        "chip_rice": "ಭತ್ತ ಕೃಷಿ",
        "chip_soil": "ಮಣ್ಣು ಪರೀಕ್ಷೆ",
        "chip_blight": "ಎಲೆ ಕೊಳೆ",
        "chip_pmkisan": "PM-KISAN",
        "chip_weather": "ಹವಾಮಾನ",
        "stat_intents": "ವಿಷಯಗಳು",
        "stat_accuracy": "ನಿಖರತೆ",
        "disclaimer": "ಸಾಮಾನ್ಯ ಮಾರ್ಗದರ್ಶನ ಮಾತ್ರ. ನಿಖರ ರೋಗ ಪತ್ತೆಗಾಗಿ ಹತ್ತಿರದ KVK / ಕೃಷಿ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    },
    "hi": {
        "app_title": "स्मार्ट फार्मिंग असिस्टेंट",
        "subtitle": "आपका AI कृषि सहायक",
        "greeting_banner": "नमस्ते किसान मित्र!",
        "home_intro": "फसल सलाह, मिट्टी जानकारी, रोग बचाव, मौसम और सरकारी योजनाएँ।",
        "nav_home": "होम",
        "nav_chat": "चैटबॉट",
        "nav_crops": "फसलें",
        "nav_diseases": "रोग",
        "nav_weather": "मौसम",
        "nav_schemes": "योजनाएँ",
        "nav_history": "इतिहास",
        "nav_settings": "सेटिंग्स",
        "back": "< वापस",
        "search_hint": "खोजें...",
        "ask_hint": "फसल, मिट्टी, रोग या योजना के बारे में पूछें...",
        "send": "भेजें",
        "voice": "माइक",
        "clear": "साफ़ करें",
        "refresh": "ताज़ा करें",
        "save": "सेव करें",
        "saved_msg": "सेटिंग्स सफलतापूर्वक सेव हुईं!",
        "no_data": "कोई जानकारी नहीं मिली।",
        "no_history": "अभी कोई बातचीत सेव नहीं है। चैटबॉट में सवाल पूछें!",
        "weather_city_hint": "शहर का नाम लिखें (जैसे: Delhi, Bengaluru)",
        "fetch_weather": "मौसम देखें",
        "farming_advice": "खेती मौसम सलाह",
        "forecast_5day": "पूर्वानुमान",
        "demo_mode_note": "डेमो/ऑफ़लाइन मोड (लाइव डेटा के लिए सेटिंग्स में API की डालें)",
        "live_mode_note": "लाइव OpenWeatherMap डेटा",
        "season": "मौसम",
        "climate": "जलवायु",
        "soil": "मिट्टी",
        "irrigation": "सिंचाई",
        "fertilizer": "खाद",
        "symptoms": "लक्षण",
        "prevention": "बचाव",
        "expert_note": "विशेषज्ञ सलाह",
        "benefit": "लाभ",
        "eligibility": "पात्रता",
        "how_to_apply": "आवेदन प्रक्रिया",
        "portal": "आधिकारिक पोर्टल",
        "select_language": "ऐप की भाषा चुनें",
        "default_city": "डिफ़ॉल्ट शहर",
        "api_key_label": "OpenWeatherMap API की (वैकल्पिक)",
        "model_info": "AI मॉडल स्थिति",
        "total_chats": "सेव चैट",
        "quick_actions": "त्वरित विकल्प",
        "soil_tips": "मिट्टी प्रबंधन सुझाव",
        "chip_rice": "धान खेती",
        "chip_soil": "मिट्टी जाँच",
        "chip_blight": "झुलसा रोग",
        "chip_pmkisan": "PM-KISAN",
        "chip_weather": "मौसम",
        "stat_intents": "विषय",
        "stat_accuracy": "सटीकता",
        "disclaimer": "यह सामान्य जानकारी है। सटीक निदान हेतु नजदीकी KVK या कृषि अधिकारी से संपर्क करें।",
    },
}


def tr(key: str, lang: str = "en") -> str:
    """Translate a UI key into the requested language with English fallback."""
    lang_code = lang if lang in TRANSLATIONS else "en"
    return TRANSLATIONS[lang_code].get(key, TRANSLATIONS["en"].get(key, key))


def find_multilingual_font(lang: str = "en") -> str:
    """Find the best font file available that renders English, Kannada, and Hindi.

    Search order:
    1. Bundled fonts inside assets/fonts/ (recommended for Android APK)
    2. Windows Nirmala UI (supports English + Kannada + Devanagari)
    3. Linux Noto / Lohit fonts
    4. Kivy default 'Roboto'
    """
    bundled_candidates = {
        "kn": ["NotoSansKannada-Regular.ttf", "Nirmala.ttc"],
        "hi": ["NotoSansDevanagari-Regular.ttf", "Nirmala.ttc"],
        "en": ["NotoSans-Regular.ttf", "Nirmala.ttc"],
    }
    for fname in bundled_candidates.get(lang, []) + [
        "Nirmala.ttc",
        "Nirmala.ttf",
        "NotoSansKannada-Regular.ttf",
        "NotoSansDevanagari-Regular.ttf",
    ]:
        candidate = config.FONTS_DIR / fname
        if candidate.exists():
            return str(candidate)

    system_candidates = [
        Path(r"C:\Windows\Fonts\Nirmala.ttc"),
        Path(r"C:\Windows\Fonts\Nirmala.ttf"),
        Path("/usr/share/fonts/truetype/noto/NotoSansKannada-Regular.ttf"),
        Path("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"),
        Path("/usr/share/fonts/truetype/lohit-kannada/Lohit-Kannada.ttf"),
        Path("/usr/share/fonts/truetype/lohit-devanagari/Lohit-Devanagari.ttf"),
    ]
    for path in system_candidates:
        if path.exists():
            return str(path)

    return "Roboto"
