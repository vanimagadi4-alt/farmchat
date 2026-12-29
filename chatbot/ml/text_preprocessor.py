"""Unicode-safe NLP text preprocessing for English, Kannada, and Hindi.

This module uses NLTK for English stopwords and lemmatization when corpora are
available locally, and gracefully falls back to a built-in stopword list if
running offline. Crucially, it preserves Indic combining marks (matras) used
by Kannada and Devanagari (Hindi) scripts.
"""

from __future__ import annotations

import re
import unicodedata
from typing import List

# Built-in fallback English stopwords (keeps domain question words safe)
FALLBACK_EN_STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "am", "be", "been", "being",
    "of", "at", "by", "for", "with", "to", "from", "in", "on", "into", "and",
    "or", "but", "this", "that", "these", "those", "it", "its", "my", "me",
    "i", "you", "your", "we", "our", "they", "their", "do", "does", "did",
    "please", "can", "could", "will", "would", "should", "tell", "about",
}

_NLTK_READY = False
_EN_STOPWORDS = set(FALLBACK_EN_STOPWORDS)
_LEMMATIZER = None


def _init_nltk() -> None:
    """Safely initialize optional NLTK stopwords and lemmatizer without network blocking."""
    global _NLTK_READY, _EN_STOPWORDS, _LEMMATIZER
    if _NLTK_READY:
        return
    _NLTK_READY = True
    try:
        from nltk.corpus import stopwords
        from nltk.stem import WordNetLemmatizer

        try:
            loaded = set(stopwords.words("english"))
            # Keep interrogatives that help intent detection (e.g., how, what, when, which)
            keep_words = {"how", "what", "when", "where", "which", "why", "will"}
            _EN_STOPWORDS = (loaded - keep_words) | {"please"}
        except LookupError:
            _EN_STOPWORDS = set(FALLBACK_EN_STOPWORDS)

        try:
            lem = WordNetLemmatizer()
            lem.lemmatize("crops")  # Verify wordnet corpus exists
            _LEMMATIZER = lem
        except LookupError:
            _LEMMATIZER = None
    except ImportError:
        _EN_STOPWORDS = set(FALLBACK_EN_STOPWORDS)
        _LEMMATIZER = None


def detect_language(text: str) -> str:
    """Detect script language: 'kn' (Kannada), 'hi' (Hindi), or 'en' (English/Latin)."""
    if not text:
        return "en"
    kn_count = sum(1 for ch in text if "\u0C80" <= ch <= "\u0CFF")
    hi_count = sum(1 for ch in text if "\u0900" <= ch <= "\u097F")
    if kn_count > hi_count and kn_count >= 1:
        return "kn"
    if hi_count > kn_count and hi_count >= 1:
        return "hi"
    return "en"


def _strip_punctuation_keep_unicode(text: str) -> str:
    """Keep letters (L), combining marks/matras (M), numbers (N), and spaces."""
    cleaned_chars: List[str] = []
    for ch in text:
        category = unicodedata.category(ch)
        if category[0] in ("L", "M", "N") or ch.isspace():
            cleaned_chars.append(ch)
        else:
            cleaned_chars.append(" ")
    return "".join(cleaned_chars)


def preprocess_text(text: str) -> str:
    """Clean and normalize user text for TF-IDF vectorization.

    Steps:
    1. Normalize Unicode (NFC) and convert to lowercase.
    2. Remove punctuation while preserving Kannada/Hindi letters & vowel marks.
    3. Tokenize by whitespace.
    4. For pure ASCII/English tokens: remove common stopwords & lemmatize.
    5. Re-join cleaned tokens (falls back to normalized string if all filtered).
    """
    if not isinstance(text, str):
        return ""

    _init_nltk()
    normalized = unicodedata.normalize("NFC", text).lower().strip()
    without_punct = _strip_punctuation_keep_unicode(normalized)
    without_punct = re.sub(r"\s+", " ", without_punct).strip()

    if not without_punct:
        return ""

    tokens = without_punct.split()
    processed_tokens: List[str] = []
    for tok in tokens:
        if tok.isascii() and tok.isalpha():
            if tok in _EN_STOPWORDS:
                continue
            if _LEMMATIZER is not None:
                tok = _LEMMATIZER.lemmatize(tok)
        processed_tokens.append(tok)

    # Preserve original cleaned text if every token was a stopword (e.g. "hi")
    return " ".join(processed_tokens) if processed_tokens else without_punct
