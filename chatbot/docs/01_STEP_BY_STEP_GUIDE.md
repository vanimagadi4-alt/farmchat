# Complete Step-by-Step Development Guide (Beginner-Friendly)

This guide walks you through every single stage used to build the **Smart Farming Assistant Chatbot**, so you can understand, modify, explain in your viva, and rebuild any part of the project.

---

## Stage 1: Software Installation
1. **Python 3.10** (recommended for Kivy & scikit-learn compatibility on Windows):
   - Download from https://www.python.org/downloads/
   - Check **"Add Python to PATH"** during installation.
2. **VS Code**:
   - Download from https://code.visualstudio.com/
   - Install the official **Python** extension by Microsoft.
3. Verify in PowerShell:
   ```powershell
   py -3.10 --version
   ```
   Expected output: `Python 3.10.0` (or similar 3.10.x).

---

## Stage 2: Python Environment Setup
Using a virtual environment isolates project libraries cleanly.
```powershell
cd "C:\Users\DELL\OneDrive\Desktop\chatbot"
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```
*(Optional)* Download NLTK English stopwords & WordNet corpora:
```powershell
.\.venv\Scripts\python.exe -c "import nltk; nltk.download('stopwords'); nltk.download('wordnet')"
```
Note: Even without downloading NLTK corpora, `ml/text_preprocessor.py` includes a built-in fallback stopword list so the app still runs offline!

---

## Stage 3: Project Folder Structure
Every file has one clear responsibility:
- `data/` — JSON intent dataset + crop/disease/soil/scheme guides.
- `ml/` — NLP preprocessing, CSV builder, model training, evaluation.
- `models/` — Saved `.joblib` model files, metrics JSON, confusion matrix PNG.
- `backend/` — SQLite database, chatbot prediction engine, weather API, localization, voice wrapper.
- `ui/` — Kivy theme, reusable rounded widgets, and all 8 mobile screens.
- `database/` — SQLite database (`smart_farming.db`).
- `tests/` — Automated `pytest` checks.
- `docs/` — Diagrams, report, PPT deck, test results, APK guide.

---

## Stage 4: Dataset Creation
- Open **`data/farming_intents.json`**.
- Each intent object has:
  - `tag`: unique label (e.g., `"crop_rice"`, `"scheme_pm_kisan"`).
  - `category`: topic group (`conversation`, `crop`, `soil`, `disease`, `weather`, `scheme`).
  - `patterns`: example farmer questions in **English, Kannada, and Hindi**.
  - `responses`: verified answers in `en`, `kn`, and `hi`.
- Convert JSON to a tabular Pandas CSV:
  ```powershell
  .\.venv\Scripts\python.exe ml\generate_dataset.py
  ```
- Output file: `data/farming_dataset.csv` (inspect it directly in Excel or VS Code!).

---

## Stage 5: AI Model Training (TF-IDF + Logistic Regression)
How it works in simple terms:
1. **Text Preprocessing (`ml/text_preprocessor.py`)**:
   - Converts text to lowercase and removes punctuation.
   - Keeps Kannada and Hindi vowel marks (matras) intact using Unicode categories.
   - Filters common English stopwords and lemmatizes words when NLTK data exists.
2. **Feature Extraction (`TfidfVectorizer`)**:
   - Converts text into numerical scores (TF-IDF = *Term Frequency × Inverse Document Frequency*).
   - Uses a `FeatureUnion` combining **word n-grams (1–2)** (captures phrases like `"pm kisan"`) and **character n-grams (3–5)** (handles typos and Kannada/Hindi words cleanly).
3. **Classification (`LogisticRegression`)**:
   - Learns weights that map TF-IDF scores to probability scores for each intent.
   - Evaluated with an **80/20 stratified train/test split** AND **5-fold cross-validation**.
4. **Saving with Joblib**:
   - Saves `intent_model.joblib`, `tfidf_vectorizer.joblib`, and `label_encoder.joblib` inside `models/`.

Run:
```powershell
.\.venv\Scripts\python.exe ml\train_model.py
.\.venv\Scripts\python.exe ml\evaluate_model.py
```

---

## Stage 6: Chatbot Development
File: **`backend/chatbot_engine.py`**
- Loads the saved Joblib model & vectorizer (fast startup, no retraining needed).
- Detects whether the typed message is English, Kannada, or Hindi.
- Predicts intent + confidence probability.
- If confidence `< 0.22`, replies politely with the **fallback message** instead of guessing wrongly.
- Saves every user message, bot reply, intent, confidence, language, and timestamp into SQLite.

Test in terminal:
```powershell
.\.venv\Scripts\python.exe cli_chatbot.py
```

---

## Stage 7: Mobile Application UI Development (Kivy)
Files: **`main.py`**, **`ui/app.py`**, **`ui/widgets.py`**, **`ui/smart_farming.kv`**, and **`ui/screens/*.py`**.
Built with a modern **green-and-white agricultural theme** across **8 screens**:
1. Home Dashboard (`home_screen.py`)
2. AI Chatbot (`chatbot_screen.py`)
3. Crop Guidance & Soil Tips (`crop_guidance_screen.py`)
4. Plant Disease Info (`disease_screen.py`)
5. Weather & Advisories (`weather_screen.py`)
6. Government Schemes (`schemes_screen.py`)
7. Chat History (`history_screen.py`)
8. Settings & Language Selection (`settings_screen.py`)

Run the app:
```powershell
.\.venv\Scripts\python.exe main.py
```

---

## Stage 8: SQLite Database Integration
File: **`backend/database.py`**
- Automatically creates `database/smart_farming.db` with two tables:
  - `chat_history` (`id`, `user_message`, `bot_response`, `intent`, `confidence`, `language`, `timestamp`)
  - `user_preferences` (`key`, `value`, `updated_at`)
- Supports searching, filtering by intent, deleting single entries, and clearing history.

---

## Stage 9: Weather API Integration
File: **`backend/weather_service.py`**
- Integrates **OpenWeatherMap** (`/data/2.5/weather` and `/data/2.5/forecast`).
- Converts live readings (temperature, humidity, wind, rain) into practical **farming advisories**.
- Gracefully falls back to clearly labeled **Demo/Offline Mode** if no API key is entered or there is no internet connection.

---

## Stage 10: Testing & Debugging
Run the complete automated test suite:
```powershell
.\.venv\Scripts\pytest.exe -v
```
Common troubleshooting:
- **`ModuleNotFoundError`**: make sure you use `.\.venv\Scripts\python.exe` (not global Python).
- **Kannada/Hindi boxes**: Windows uses `C:\Windows\Fonts\Nirmala.ttc` automatically. On Linux/Android, place Noto Sans Kannada & Devanagari TTFs in `assets/fonts/`.
- **Weather shows Demo Mode**: add a free OpenWeatherMap API key in **Settings** or `.env`.

---

## Stage 11: Android APK Generation
See **`docs/06_ANDROID_APK_GUIDE.md`** for exact step-by-step Buildozer commands using **WSL2 (Ubuntu)** or **Google Colab**.
