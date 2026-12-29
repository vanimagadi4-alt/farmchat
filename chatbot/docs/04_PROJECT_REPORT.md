# Project Report: AI-Powered Smart Farming Assistant Chatbot

**Project Title:** Smart Farming Assistant Chatbot  
**Domain:** Artificial Intelligence, Natural Language Processing, Smart Agriculture  
**Platform:** Python / Kivy (Android Target)  
**Database:** SQLite  
**Languages Supported:** English, Kannada (ಕನ್ನಡ), Hindi (हिंदी)

---

## 1. Abstract
Rural farmers frequently face delayed access to reliable crop cultivation guidance, soil management advice, plant disease prevention tips, weather forecasts, and verified government agricultural scheme information. Language barriers further limit the usability of existing web portals. This project presents the **Smart Farming Assistant Chatbot**, an AI-powered, lightweight, multilingual mobile application developed in Python using **Natural Language Processing (NLP)**, **TF-IDF feature extraction**, **Logistic Regression**, **Kivy**, and **SQLite**. The chatbot accurately classifies farmer queries across 26 agricultural intents in English, Kannada, and Hindi, responds with practical verified guidance, gracefully handles unknown queries, integrates OpenWeatherMap weather advisories (with offline demo fallback), and stores conversation history persistently on the device.

---

## 2. Introduction & Problem Statement
Agriculture supports the livelihood of millions of rural families. However, small and marginal farmers often struggle with:
- Unpredictable weather conditions and lack of timely farming advisories.
- Difficulty diagnosing early symptoms of plant diseases and pest attacks.
- Overuse or imbalance of chemical fertilizers due to skipped soil testing.
- Limited awareness of eligibility and application steps for schemes such as PM-KISAN, PMFBY, KCC, and Soil Health Card.
- Apps that work only in English or require high-end devices and constant internet access.

**Objective:** Build a simple, green-and-white, beginner-friendly mobile chatbot that works smoothly in English, Kannada, and Hindi and provides offline-ready ML intent classification plus structured agricultural resources.

---

## 3. Literature Survey & Existing Systems
- **Traditional Helplines (e.g., Kisan Call Centres):** Valuable human expertise, but wait times occur during peak seasons and past conversations are not saved on the farmer's phone.
- **Static Agricultural Portals:** Rich official data (PM-KISAN, PMFBY, SHC), but navigating multiple English-heavy web menus is challenging on small screens.
- **Rule-Based Chatbots:** Simple keyword matching breaks easily when farmers phrase questions differently or make spelling errors.
- **Proposed ML Approach (TF-IDF + Logistic Regression):** Lightweight, fast, interpretable, runs locally without expensive cloud GPUs, and combines **word + character n-grams** for robust multilingual intent recognition.

---

## 4. System Requirements
### Software Requirements
- Operating System: Windows 10/11 (development), Linux/WSL2 (APK build), Android 5.0+ (target).
- Programming Language: Python 3.10.
- Libraries: `scikit-learn`, `pandas`, `numpy`, `nltk`, `joblib`, `requests`, `matplotlib`, `kivy`, `sqlite3`, `pytest`.
- IDE: Visual Studio Code.

### Hardware Requirements
- Development PC: Dual-core CPU, 4 GB+ RAM, 1 GB free disk space.
- Android Device: Any smartphone with 2 GB+ RAM running Android 5.0 (API 21) or higher.

---

## 5. Methodology
1. **Dataset Construction:** Curated a balanced multilingual dataset (`data/farming_intents.json`) covering **26 intents** across conversation, crops, irrigation, fertilizers, soil, plant diseases, weather, and government schemes in English, Kannada, and Hindi (plus common transliterated keywords).
2. **Unicode-Safe NLP Preprocessing (`ml/text_preprocessor.py`):**
   - Lowercasing and Unicode NFC normalization.
   - Punctuation removal while preserving Indic letters and combining vowel signs (matras) used in Kannada and Devanagari.
   - English stopword filtering and WordNet lemmatization (with offline fallback).
3. **Feature Engineering (TF-IDF):**
   - Combined word n-grams `(1, 2)` and character n-grams `char_wb (3, 5)` via `FeatureUnion` with `sublinear_tf=True`.
4. **Model Training (`ml/train_model.py`):**
   - Trained a balanced `LogisticRegression` classifier (`C=8.0`, `max_iter=2000`).
   - Evaluated using an 80/20 stratified train/test split and stratified cross-validation.
   - Persisted model artifacts via `joblib`.
5. **Confidence-Aware Inference (`backend/chatbot_engine.py`):**
   - Applies a confidence threshold (`0.22`) so out-of-domain queries receive a polite fallback suggestion instead of a wrong answer.
6. **Mobile UI & Persistence:**
   - Designed 8 clean Kivy screens styled in agricultural green and white.
   - Integrated SQLite (`database/smart_farming.db`) for conversation history and user preferences.

---

## 6. Modules Description
1. **Home Dashboard:** Greeting banner, model metrics badges, chat count, and card navigation.
2. **AI Chatbot:** Message bubbles, quick prompt chips, confidence tags, optional microphone button.
3. **Crop Guidance & Soil Management:** Searchable guide for 10 major crops plus soil testing, pH, and organic fertility tips.
4. **Plant Disease Information:** Symptoms, prevention, and prominent expert consultation reminder (KVK).
5. **Weather Information:** OpenWeatherMap API current & 5-day forecast + rule-based farming advisories + demo/offline mode.
6. **Government Schemes:** Verified portals (PM-KISAN, PMFBY, KCC, SHC, PMKSY, e-NAM, Raitha Mitra/Bhoomi) with clickable links.
7. **Chat History:** SQLite-powered searchable & intent-filterable conversation log with timestamps.
8. **Settings & Language Selection:** Instant UI switching between English, Kannada, and Hindi, city & API key storage, model info.

---

## 7. Results & Evaluation
- **Dataset:** 639 multilingual patterns (`en`: 299, `kn`: 171, `hi`: 169) across **26 intents**.
- **Hold-out Test Accuracy (80/20 split):** **79.69%** (511 train / 128 test).
- **Macro Precision / Recall / F1:** **82.53% / 79.33% / 78.34%**.
- **5-Fold Stratified Cross-Validation Accuracy:** **74.02% (± 2.28%)**.
- **Live Multilingual Sample Queries:** **13 / 13 (100%)** correctly routed (including Kannada, Hindi, and out-of-domain fallback).
- **Automated Pytest Suite:** **13 passed, 1 skipped** (the Kivy runtime smoke test was skipped solely due to Windows Application Control blocking `kivy._clock.pyd` on the build host; all 12 UI files passed syntax/AST verification).

See `docs/03_TEST_CASES_AND_RESULTS.md`, `models/model_metrics.json`, and `models/confusion_matrix.png` for full breakdowns.

---

## 8. Limitations & Disclaimer
- Plant disease guidance is informational; it does **not** replace laboratory or field diagnosis by an agricultural expert/KVK.
- Government scheme terms, premiums, and deadlines may change; users are linked directly to official `.gov.in` portals.
- Kivy's default SDL2 text renderer handles English cleanly and displays Kannada/Hindi via system `Nirmala.ttc` on Windows; for perfect Indic complex-script shaping on Android, HarfBuzz-enabled rendering or bundled Noto fonts are recommended.

---

## 9. Conclusion & Future Scope
The **Smart Farming Assistant Chatbot** successfully demonstrates how lightweight NLP and machine learning can power a practical, multilingual mobile assistant tailored for rural farmers.

**Future Enhancements:**
- Image-based plant disease detection using a CNN / MobileNet model (camera upload).
- Offline speech-to-text & text-to-speech (Kannada/Hindi voice replies).
- Live APMC mandi market price integration via Agmarknet / data.gov.in API.
- Regional expansion to additional Indian languages (Telugu, Tamil, Marathi).

---

## 10. References
1. Scikit-learn Documentation — TF-IDF & Logistic Regression: https://scikit-learn.org
2. Kivy Framework Documentation: https://kivy.org/doc/stable/
3. OpenWeatherMap API Documentation: https://openweathermap.org/api
4. PM-KISAN Official Portal: https://pmkisan.gov.in
5. Pradhan Mantri Fasal Bima Yojana (PMFBY): https://pmfby.gov.in
6. Soil Health Card Portal: https://soilhealth.dac.gov.in
7. PMKSY Portal: https://pmksy.gov.in
8. e-NAM Portal: https://enam.gov.in
9. Karnataka Raitha Mitra: https://raitamitra.karnataka.gov.in
