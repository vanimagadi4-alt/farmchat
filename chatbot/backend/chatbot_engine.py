"""AI Chatbot Engine powered by TF-IDF + Logistic Regression and SQLite history."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib

import config
from backend.database import DatabaseManager
from ml.text_preprocessor import detect_language, preprocess_text


FALLBACK_RESPONSES = {
    "en": (
        "Sorry, I did not fully understand that question. "
        "I am trained to help with farming topics like crops (rice, wheat, ragi, maize, tomato, cotton), "
        "soil testing, plant diseases, weather tips, and government schemes (PM-KISAN, PMFBY, KCC). "
        "Please try rephrasing or type 'help'."
    ),
    "kn": (
        "ಕ್ಷಮಿಸಿ, ನಿಮ್ಮ ಪ್ರಶ್ನೆ ನನಗೆ ಸಂಪೂರ್ಣವಾಗಿ ಅರ್ಥವಾಗಲಿಲ್ಲ. "
        "ದಯವಿಟ್ಟು ಬೆಳೆಗಳು (ಭತ್ತ, ಗೋಧಿ, ರಾಗಿ, ಟೊಮ್ಯಾಟೊ), ಮಣ್ಣು ಪರೀಕ್ಷೆ, ಸಸ್ಯ ರೋಗಗಳು, ಹವಾಮಾನ "
        "ಅಥವಾ ಸರ್ಕಾರಿ ಯೋಜನೆಗಳ (PM-KISAN, PMFBY, KCC) ಬಗ್ಗೆ ಕೇಳಿ ಅಥವಾ 'ಸಹಾಯ' ಎಂದು ಟೈಪ್ ಮಾಡಿ."
    ),
    "hi": (
        "क्षमा करें, मैं आपका प्रश्न पूरी तरह समझ नहीं पाया। "
        "कृपया फसल (धान, गेहूँ, रागी, टमाटर, कपास), मिट्टी जाँच, पौधों के रोग, मौसम "
        "या सरकारी योजनाओं (PM-KISAN, PMFBY, KCC) के बारे में पूछें या 'मदद' लिखें।"
    ),
}

EMPTY_INPUT_RESPONSES = {
    "en": "Please type a farming question so I can help you!",
    "kn": "ದಯವಿಟ್ಟು ಕೃಷಿ ಸಂಬಂಧಿತ ಪ್ರಶ್ನೆಯನ್ನು ಟೈಪ್ ಮಾಡಿ!",
    "hi": "कृपया खेती से जुड़ा कोई प्रश्न लिखें!",
}


class SmartFarmingChatbot:
    """Predicts user intent with Joblib ML artifacts and returns multilingual answers."""

    def __init__(
        self,
        db: Optional[DatabaseManager] = None,
        model_path: Path = config.MODEL_PATH,
        vectorizer_path: Path = config.VECTORIZER_PATH,
        intents_path: Path = config.INTENTS_PATH,
    ) -> None:
        self.db = db or DatabaseManager()
        self.model_path = Path(model_path)
        self.vectorizer_path = Path(vectorizer_path)
        self.intents_path = Path(intents_path)

        self.model = None
        self.vectorizer = None
        self.responses_map: Dict[str, Dict[str, str]] = {}
        self.metrics: Dict[str, Any] = {}
        self.load_resources()

    def load_resources(self) -> None:
        """Load intents JSON, trained ML model, TF-IDF vectorizer, and stored metrics."""
        if self.intents_path.exists():
            with open(self.intents_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.responses_map = {
                item["tag"]: item["responses"] for item in data.get("intents", [])
            }

        if self.model_path.exists() and self.vectorizer_path.exists():
            self.model = joblib.load(self.model_path)
            self.vectorizer = joblib.load(self.vectorizer_path)

        if config.METRICS_PATH.exists():
            with open(config.METRICS_PATH, "r", encoding="utf-8") as f:
                self.metrics = json.load(f)

    def predict_intent(self, user_text: str) -> Dict[str, Any]:
        """Classify text into an intent tag and return confidence score + top candidates."""
        if not self.model or not self.vectorizer:
            return {"intent": "unknown", "confidence": 0.0, "top_intents": []}

        cleaned = preprocess_text(user_text)
        if not cleaned:
            return {"intent": "unknown", "confidence": 0.0, "top_intents": []}

        vec = self.vectorizer.transform([cleaned])
        probs = self.model.predict_proba(vec)[0]
        sorted_indices = probs.argsort()[::-1]

        best_idx = int(sorted_indices[0])
        best_intent = str(self.model.classes_[best_idx])
        best_conf = float(probs[best_idx])

        top_intents: List[Dict[str, Any]] = [
            {
                "intent": str(self.model.classes_[int(i)]),
                "confidence": round(float(probs[int(i)]), 4),
            }
            for i in sorted_indices[:3]
        ]

        if best_conf < config.CONFIDENCE_THRESHOLD:
            return {
                "intent": "unknown",
                "confidence": round(best_conf, 4),
                "top_intents": top_intents,
            }

        return {
            "intent": best_intent,
            "confidence": round(best_conf, 4),
            "top_intents": top_intents,
        }

    def get_response(
        self,
        user_text: str,
        preferred_language: Optional[str] = None,
        save_to_db: bool = True,
    ) -> Dict[str, Any]:
        """Process a user query end-to-end and optionally persist it to SQLite."""
        text = (user_text or "").strip()
        detected_lang = detect_language(text)
        # If the farmer types directly in Kannada/Hindi, reply in that script.
        # Otherwise use their selected app language preference.
        if detected_lang in ("kn", "hi"):
            reply_lang = detected_lang
        elif preferred_language in config.SUPPORTED_LANGUAGES:
            reply_lang = preferred_language
        else:
            reply_lang = self.db.get_preference("language", config.DEFAULT_LANGUAGE) or "en"

        if not text:
            return {
                "user_message": "",
                "bot_response": EMPTY_INPUT_RESPONSES.get(reply_lang, EMPTY_INPUT_RESPONSES["en"]),
                "intent": "empty",
                "confidence": 0.0,
                "language": reply_lang,
                "top_intents": [],
            }

        prediction = self.predict_intent(text)
        intent = prediction["intent"]
        confidence = prediction["confidence"]

        if intent in self.responses_map:
            intent_replies = self.responses_map[intent]
            reply_text = intent_replies.get(reply_lang) or intent_replies.get("en")
        else:
            reply_text = FALLBACK_RESPONSES.get(reply_lang, FALLBACK_RESPONSES["en"])

        if save_to_db:
            self.db.save_message(
                user_message=text,
                bot_response=reply_text,
                intent=intent,
                confidence=confidence,
                language=reply_lang,
            )

        return {
            "user_message": text,
            "bot_response": reply_text,
            "intent": intent,
            "confidence": confidence,
            "language": reply_lang,
            "top_intents": prediction["top_intents"],
        }
