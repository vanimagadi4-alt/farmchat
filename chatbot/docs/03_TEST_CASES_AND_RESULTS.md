# Test Cases and Actual Execution Results

All results below were measured directly in `C:\Users\DELL\OneDrive\Desktop\chatbot` using Python 3.10.0 (`pytest 8.4.2`).

---

## 1. Machine Learning Model Evaluation Results

Source: `models/model_metrics.json` (trained at `2026-12-29 21:43:06`)

| Metric | Result |
|---|---|
| Total Dataset Samples | **639** (`en`: 299, `kn`: 171, `hi`: 169) |
| Number of Intents | **26** |
| Train / Hold-out Test Split | **511 / 128** (80/20, stratified by intent + language) |
| Hold-out Test Accuracy | **79.69%** |
| Macro Precision | **82.53%** |
| Macro Recall | **79.33%** |
| Macro F1-Score | **78.34%** |
| Weighted F1-Score | **78.29%** |
| 5-Fold Stratified CV Accuracy | **74.02% (± 2.28%)** |

Confusion matrix chart saved at: **`models/confusion_matrix.png`**.

### Improvement Comparison (Iterative Engineering)
| Version | Dataset Size | Char N-Grams | LogisticRegression `C` | Hold-out Accuracy | 5-Fold CV Accuracy |
|---|---:|---|---:|---:|---:|
| v1.0.0 (initial) | 424 | `(3, 5)` | 8.0 | 57.65% | 51.64% (± 3.17%) |
| **v1.1.0 (final)** | **639** | **`(2, 5)`** | **12.0** | **79.69%** | **74.02% (± 2.28%)** |

---

## 2. Live Sample Query Predictions (`ml/evaluate_model.py`)

| # | Query | Language | Expected Intent | Predicted Intent | Confidence | Status |
|---|---|---|---|---|---:|---|
| 1 | `Hello good morning` | EN | `greeting` | `greeting` | 96.6% | PASS |
| 2 | `How to grow rice in kharif season?` | EN | `crop_rice` | `crop_rice` | 74.5% | PASS |
| 3 | `Best fertilizer for wheat crop` | EN | `crop_wheat` | `crop_wheat` | 83.4% | PASS |
| 4 | `Tomato leaves have brown spots` | EN | `disease_blight` | `disease_blight` | 84.2% | PASS |
| 5 | `How to test my farm soil pH?` | EN | `soil_testing` | `soil_testing` | 87.2% | PASS |
| 6 | `Will it rain today?` | EN | `weather_query` | `weather_query` | 93.0% | PASS |
| 7 | `Tell me about PM Kisan 6000 scheme` | EN | `scheme_pm_kisan` | `scheme_pm_kisan` | 99.8% | PASS |
| 8 | `How to apply for crop insurance PMFBY?` | EN | `scheme_pmfby` | `scheme_pmfby` | 98.4% | PASS |
| 9 | `ಭತ್ತ ಬೆಳೆಯುವುದು ಹೇಗೆ?` | KN | `crop_rice` | `crop_rice` | 81.3% | PASS |
| 10 | `ಪಿಎಂ ಕಿಸಾನ್ ಯೋಜನೆ ಮಾಹಿತಿ` | KN | `scheme_pm_kisan` | `scheme_pm_kisan` | 86.4% | PASS |
| 11 | `धान की खेती कैसे करें` | HI | `crop_rice` | `crop_rice` | 81.0% | PASS |
| 12 | `पीएम किसान योजना की जानकारी` | HI | `scheme_pm_kisan` | `scheme_pm_kisan` | 86.1% | PASS |
| 13 | `Tell me a joke about space rockets` | EN | fallback | `fallback (unknown)` | 8.9% | PASS |

**Sample Prediction Score: 13 / 13 (100%)**

---

## 3. Automated Pytest Suite Results

Command: `.\.venv\Scripts\pytest.exe -v tests`

| Test ID | Test File | Test Function | Purpose | Result |
|---|---|---|---|---|
| TC-01 | `test_ml_model.py` | `test_detect_language_scripts` | Detects EN / KN / HI scripts accurately | **PASSED** |
| TC-02 | `test_ml_model.py` | `test_preprocess_preserves_indic_and_cleans_english` | Preserves Kannada/Hindi matras, cleans EN punctuation | **PASSED** |
| TC-03 | `test_ml_model.py` | `test_dataset_integrity` | Verifies ≥200 rows, ≥20 intents, all 3 languages | **PASSED** |
| TC-04 | `test_ml_model.py` | `test_trained_model_artifacts_exist_and_meet_accuracy` | Confirms Joblib/JSON/PNG artifacts & ≥70% accuracy | **PASSED** |
| TC-05 | `test_database.py` | `test_database_chat_history_crud` | SQLite insert, search, intent filter, timestamp, delete, clear | **PASSED** |
| TC-06 | `test_database.py` | `test_database_preferences` | SQLite preference save/retrieve/default fallback | **PASSED** |
| TC-07 | `test_chatbot_engine.py` | `test_chatbot_english_intents` | End-to-end greeting, rice, PM-KISAN, blight + SQLite log | **PASSED** |
| TC-08 | `test_chatbot_engine.py` | `test_chatbot_kannada_and_hindi` | End-to-end Kannada & Hindi prediction + script reply | **PASSED** |
| TC-09 | `test_chatbot_engine.py` | `test_chatbot_empty_and_unknown_queries` | Empty input & gibberish trigger polite fallback | **PASSED** |
| TC-10 | `test_services.py` | `test_weather_demo_and_farming_advice` | Weather demo fallback, 5-day forecast, rain/wind advisories | **PASSED** |
| TC-11 | `test_services.py` | `test_knowledge_base_multilingual_and_search` | Crops, diseases, schemes load in EN/KN/HI & search | **PASSED** |
| TC-12 | `test_services.py` | `test_localization_and_font_detection` | EN/KN/HI UI strings & `Nirmala.ttc` detection | **PASSED** |
| TC-13 | `test_services.py` | `test_voice_service_graceful` | Optional voice service degrades cleanly without PyAudio | **PASSED** |
| TC-14 | `test_app_smoke.py` | `test_all_eight_screens_initialize_and_switch_languages` | Kivy 8-screen launch & language refresh | **SKIPPED*** |

**Summary:** `13 passed, 1 skipped in 12.63s` (Exit Code: `0`).

> **\*Note on TC-14 (Environment Policy):** On this specific Windows machine, Windows Application Control / Smart App Control blocked Kivy's Cython extension `kivy._clock.pyd` (`ImportError: DLL load failed while importing _clock: An Application Control policy has blocked this file.`). All 12 UI Python files passed full `compileall` and `ast.parse` syntax verification with zero errors. The Kivy GUI smoke test runs automatically on standard Windows, Linux, or Android environments where Kivy native extensions are allowed.

---

## 4. Syntax & Artifact Checks

| Check | Result |
|---|---|
| `python -m compileall` (all project modules) | **Exit code 0 (0 errors)** |
| `ast.parse` across all 12 Kivy UI files | **12/12 OK** |
| SQLite initialization (`database/smart_farming.db`) | **Created & verified (`28,672 bytes`)** |
| `scripts/check_env.py` | **Overall Status: READY!** |
