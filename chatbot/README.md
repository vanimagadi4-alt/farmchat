# Smart Farming Assistant Chatbot

An **AI-powered, multilingual mobile chatbot** built with **Python, NLP (TF-IDF + Logistic Regression), Kivy, and SQLite** to support rural farmers with crop cultivation guidance, soil management, plant disease prevention, weather advisories, and verified government agricultural schemes.

Supports **English**, **ಕನ್ನಡ (Kannada)**, and **हिंदी (Hindi)**.

---

## Quick Start (Windows / VS Code)

1. Open the project root (`C:\Users\DELL\OneDrive\Desktop\chatbot\farmchat`) in **VS Code**.
2. Open the VS Code terminal and verify the virtual environment:
   ```powershell
   .\.venv\Scripts\python.exe .\chatbot\scripts\check_env.py
   ```
3. *(Optional)* Retrain the AI model (pre-trained model is already included in `models/`):
   ```powershell
   Set-Location .\chatbot
   ..\.venv\Scripts\python.exe .\ml\train_model.py
   ```
4. Test the chatbot in **terminal mode**:
   ```powershell
   ..\.venv\Scripts\python.exe .\cli_chatbot.py
   ```
5. Launch the **Kivy Mobile App**:
   ```powershell
   ..\.venv\Scripts\python.exe .\main.py
   ```
6. Run the **automated test suite**:
   ```powershell
   ..\.venv\Scripts\python.exe -m pytest -v
   ```

## Run in the local browser

The desktop Kivy window requires native Windows DLL support. As a no-install browser
fallback, start the mobile-style localhost interface:

```powershell
Set-Location C:\Users\DELL\OneDrive\Desktop\chatbot\farmchat
.\.venv\Scripts\python.exe .\chatbot\web_app.py 8000
```

Then open <http://localhost:8000>.

*(Optional)* For **live weather data**, copy `.env.example` to `.env`, add your free [OpenWeatherMap](https://openweathermap.org/api) API key, or enter it inside the app's **Settings** screen. Without an API key, the app runs smoothly in clearly labeled **Demo/Offline Mode**.

---

## Project Structure

```text
chatbot/
├── main.py                        # Launches the Kivy mobile app (8 screens)
├── cli_chatbot.py                 # Terminal-based chatbot for quick testing
├── config.py                      # Central configuration (paths, colors, thresholds)
├── requirements.txt               # Python package list
├── buildozer.spec                 # Android APK build specification
├── .env.example                   # Optional OpenWeatherMap API key template
├── data/                          # Multilingual datasets & verified knowledge bases
│   ├── farming_intents.json       # Intent patterns & EN/KN/HI answers
│   ├── farming_dataset.csv        # Processed CSV training dataset
│   ├── crops_data.json            # 10 crop cultivation guides
│   ├── diseases_data.json         # 6 common plant diseases + expert notes
│   ├── soil_data.json             # Soil testing, pH, and organic fertility guide
│   └── schemes_data.json          # 7 verified govt schemes + official URLs
├── ml/                            # NLP & Machine Learning pipeline
│   ├── text_preprocessor.py       # Unicode-safe EN/KN/HI cleaner + NLTK support
│   ├── generate_dataset.py        # JSON -> Pandas CSV dataset builder
│   ├── train_model.py             # TF-IDF + Logistic Regression trainer & charts
│   └── evaluate_model.py          # Standalone evaluation & sample tester
├── models/                        # Saved Joblib artifacts & evaluation plots
│   ├── intent_model.joblib
│   ├── tfidf_vectorizer.joblib
│   ├── label_encoder.joblib
│   ├── model_metrics.json
│   └── confusion_matrix.png
├── backend/                       # Core application logic
│   ├── database.py                # SQLite manager (history, timestamps, prefs)
│   ├── chatbot_engine.py          # Prediction, confidence threshold, fallback
│   ├── weather_service.py         # OpenWeatherMap API + farming advisories
│   ├── knowledge_base.py          # Searchable loader for crops/diseases/soil/schemes
│   ├── localization.py            # EN/KN/HI UI strings & Indic font detector
│   └── voice_service.py           # Optional microphone voice input wrapper
├── ui/                            # Kivy mobile UI (green & white theme)
│   ├── smart_farming.kv
│   ├── widgets.py
│   ├── app.py
│   └── screens/                   # All 8 screens
├── database/
│   └── smart_farming.db           # SQLite database file
├── tests/                         # Pytest automated test suite
├── scripts/
│   └── check_env.py               # Environment diagnostic script
└── docs/                          # Complete college assignment documentation
    ├── 01_STEP_BY_STEP_GUIDE.md
    ├── 02_ARCHITECTURE_DIAGRAMS.md
    ├── 03_TEST_CASES_AND_RESULTS.md
    ├── 04_PROJECT_REPORT.md
    ├── 05_PRESENTATION_CONTENT.md
    └── 06_ANDROID_APK_GUIDE.md
```

---

## Documentation Index

- [Step-by-Step Beginner Guide](docs/01_STEP_BY_STEP_GUIDE.md)
- [System Architecture, DFD, UML & ER Diagrams](docs/02_ARCHITECTURE_DIAGRAMS.md)
- [Test Cases & Results](docs/03_TEST_CASES_AND_RESULTS.md)
- [College Project Report](docs/04_PROJECT_REPORT.md)
- [PPT Presentation Slides & Speaker Notes](docs/05_PRESENTATION_CONTENT.md)
- [Android APK Build Guide (Buildozer)](docs/06_ANDROID_APK_GUIDE.md)

---

## Disclaimer
Agricultural recommendations and plant disease information provided by this chatbot are for **general educational guidance only**. Farmers should always consult their nearest **Krishi Vigyan Kendra (KVK)** or local **Agriculture Extension Officer** for exact diagnosis, chemical dosages, and up-to-date government scheme eligibility.
