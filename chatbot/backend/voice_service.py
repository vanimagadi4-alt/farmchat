"""Optional voice input service using SpeechRecognition.

Voice input is optional: if SpeechRecognition / PyAudio are not installed
(for instance on a minimal setup), the app displays a friendly message
instead of crashing.
"""

from __future__ import annotations

from typing import Tuple


class VoiceService:
    """Wrapper around optional speech-to-text microphone input."""

    LANG_CODES = {
        "en": "en-IN",
        "kn": "kn-IN",
        "hi": "hi-IN",
    }

    @staticmethod
    def is_available() -> bool:
        try:
            import speech_recognition  # noqa: F401
            return True
        except ImportError:
            return False

    def listen_once(self, language: str = "en", timeout: int = 5) -> Tuple[bool, str]:
        """Listen to one spoken query and return (success, text_or_error)."""
        try:
            import speech_recognition as sr
        except ImportError:
            return (
                False,
                "Voice input is optional and requires SpeechRecognition + PyAudio. "
                "Please type your question instead.",
            )

        recognizer = sr.Recognizer()
        locale = self.LANG_CODES.get(language, "en-IN")
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.4)
                audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=8)
            text = recognizer.recognize_google(audio, language=locale)
            return True, text
        except sr.WaitTimeoutError:
            return False, "No speech detected. Please try again."
        except sr.UnknownValueError:
            return False, "Could not understand audio clearly. Please type or retry."
        except Exception as exc:
            return False, f"Microphone error: {exc}"
