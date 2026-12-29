# Presentation Deck Content — Smart Farming Assistant Chatbot

Use this slide-by-slide content directly in PowerPoint, Google Slides, or Canva (14 concise slides + speaker notes).

---

### Slide 1: Title Slide
- **Title:** AI-Powered Smart Farming Assistant Chatbot
- **Subtitle:** Multilingual Mobile Decision-Support System for Rural Farmers
- **Tech Stack:** Python • NLP (TF-IDF + Logistic Regression) • Kivy • SQLite
- **Presented By:** [Your Name / USN / Department / College]
- **Speaker Note:** Welcome evaluators. Today I present a multilingual AI chatbot designed to give farmers instant, simple agricultural guidance.

### Slide 2: Problem Statement
- Rural farmers need quick answers on crops, soil, diseases, weather, and govt schemes.
- Existing web portals are often complex, English-only, or require constant fast internet.
- Text-only keyword scripts fail when questions are phrased naturally in local languages.

### Slide 3: Project Objectives
- Build an intelligent NLP-based intent classification chatbot.
- Provide verified crop, soil, disease prevention, weather, and scheme information.
- Support **English, Kannada (ಕನ್ನಡ), and Hindi (हिंदी)**.
- Save conversation history and preferences in **SQLite**.
- Package into an Android-ready **Kivy** mobile application.

### Slide 4: Technology Stack
- **Language:** Python 3.10
- **AI/ML:** Scikit-learn (TF-IDF + Logistic Regression), NLTK, Joblib, Pandas, NumPy
- **UI Framework:** Kivy (Green & White agricultural theme)
- **Database:** SQLite3
- **External API:** OpenWeatherMap (with Demo/Offline fallback)
- **Testing & Packaging:** Pytest, Buildozer (Android APK)

### Slide 5: System Architecture
- Insert Mermaid diagram from `docs/02_ARCHITECTURE_DIAGRAMS.md` (Section 1).
- 4 clean layers: Presentation (8 Kivy screens) → Backend Services → AI/ML Engine → Data & APIs.

### Slide 6: Multilingual Dataset Design
- Structured JSON dataset (`data/farming_intents.json`) converted to CSV with Pandas.
- **26 Farming Intents:** greetings, help, 7 specific crops, general crops, irrigation, fertilizer, soil testing/improvement, diseases & pests, weather, and 5 scheme intents.
- Patterns written in English, Kannada, Hindi, and common transliterated phrases.

### Slide 7: NLP Preprocessing Pipeline
- Unicode NFC normalization & lowercasing.
- Preserves Indic combining vowel signs (matras) for Kannada & Hindi.
- Removes punctuation, filters English stopwords, applies lemmatization (NLTK with offline fallback).
- Automatic script language detection (`en`, `kn`, `hi`).

### Slide 8: ML Algorithm — TF-IDF + Logistic Regression
- **TF-IDF FeatureUnion:** Word n-grams `(1, 2)` + Character n-grams `(3, 5)`.
- **Logistic Regression:** `class_weight="balanced"`, fast probability output.
- **Confidence Threshold (`0.22`):** Prevents wrong guesses by triggering polite fallback replies.
- **Persistence:** Saved using `joblib` for instant offline inference.

### Slide 9: Model Evaluation & Confusion Matrix
- Embed **`models/confusion_matrix.png`**.
- Show Hold-out Test Accuracy, Macro Precision, Macro Recall, Macro F1, and 5-Fold Cross-Validation Accuracy from `models/model_metrics.json`.

### Slide 10: Mobile Application — 8 Screens
1. Home Dashboard (greeting, metrics, quick grid)
2. AI Chatbot (bubbles, quick chips, optional Mic)
3. Crop Guidance & Soil Management
4. Plant Disease Info (+ KVK expert notice)
5. Weather & Farming Advisories
6. Government Schemes (clickable official portals)
7. Chat History (search, filter, clear)
8. Settings & Language Selection (EN / KN / HI)

### Slide 11: SQLite Database & Weather API
- **`chat_history` table:** message, reply, intent, confidence, language, timestamp.
- **`user_preferences` table:** language, default city, optional API key.
- **Weather Service:** OpenWeatherMap current + 5-day forecast + rule-based farming advisories.

### Slide 12: Live Demo Script
1. Launch app (`main.py`) → show Dashboard & metrics.
2. Ask in English: *"How to grow rice?"*, *"Tomato leaf blight"*, *"PM-KISAN"*.
3. Ask in Kannada: *"ಭತ್ತ ಬೆಳೆಯುವುದು ಹೇಗೆ?"* and Hindi: *"धान की खेती कैसे करें?"*.
4. Switch app language in **Settings** → show instant multilingual UI refresh.
5. Open **Weather** and **Chat History** screens to prove API & SQLite persistence.

### Slide 13: Testing & Verification
- Summarize automated `pytest` test suite covering ML model, database CRUD, chatbot engine, weather/KB services, and all 8 Kivy screens.
- Reference `docs/03_TEST_CASES_AND_RESULTS.md`.

### Slide 14: Conclusion & Future Scope
- Delivered a functional, offline-capable, multilingual AI farming assistant.
- **Future Scope:** CNN leaf-image disease detection, offline voice TTS/STT, live APMC mandi prices, and additional regional languages.
- **Thank You — Questions?**
