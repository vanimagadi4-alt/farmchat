# System Architecture, DFD, UML & ER Diagrams

All diagrams below use **Mermaid** syntax (renders automatically in VS Code Markdown Preview, GitHub, GitLab, and mermaid.live).

---

## 1. System Architecture Diagram

```mermaid
flowchart TB
    subgraph UI["Presentation Layer (Kivy Mobile App - 8 Screens)"]
        H["Home Dashboard"]
        C["AI Chatbot Screen"]
        CG["Crop & Soil Screen"]
        D["Disease Info Screen"]
        W["Weather Screen"]
        GS["Govt Schemes Screen"]
        CH["Chat History Screen"]
        ST["Settings & Language"]
    end

    subgraph SVC["Application / Backend Layer (Python)"]
        ENG["SmartFarmingChatbot Engine"]
        KB["KnowledgeBase Service"]
        WS["WeatherService"]
        LOC["Localization (EN / KN / HI)"]
        VS["VoiceService (Optional)"]
        DB["DatabaseManager (SQLite)"]
    end

    subgraph AI["AI / ML Pipeline (NLP)"]
        PREP["Text Preprocessor\n(Unicode + NLTK)"]
        TFIDF["TF-IDF Vectorizer\n(Word + Char N-grams)"]
        LR["Logistic Regression\n(Joblib Model)"]
    end

    subgraph STORE["Data & External Layer"]
        SQL[("smart_farming.db\n(SQLite)")]
        JSON[("data/*.json\n& *.csv")]
        MOD[("models/*.joblib")]
        API["OpenWeatherMap API\n(with Offline Fallback)"]
    end

    H --> C & CG & D & W & GS & CH & ST
    C --> ENG
    C --> VS
    CG --> KB
    D --> KB
    GS --> KB
    W --> WS
    CH --> DB
    ST --> DB & LOC

    ENG --> PREP --> TFIDF --> LR
    LR --> MOD
    ENG --> JSON
    ENG --> DB
    KB --> JSON
    DB --> SQL
    WS --> API
```

---

## 2. Data Flow Diagram (DFD)

### Level 0 — Context Diagram
```mermaid
flowchart LR
    Farmer(("Farmer / User"))
    Sys["Smart Farming Assistant\nChatbot System"]
    WeatherAPI["OpenWeatherMap API"]
    Portals["Official Govt Portals\n(PM-KISAN / PMFBY / SHC)"]

    Farmer -- "Questions, City, Language, Search" --> Sys
    Sys -- "AI Answers, Crop/Disease Guides,\nWeather Tips, Scheme Details" --> Farmer
    Sys -- "City Weather Request" --> WeatherAPI
    WeatherAPI -- "Current & 5-Day Forecast" --> Sys
    Sys -- "External Link Open" --> Portals
```

### Level 1 — Functional DFD
```mermaid
flowchart TB
    U(("Farmer"))
    P1["1.0 NLP Preprocessing\n& Language Detection"]
    P2["2.0 Intent Classification\n(TF-IDF + Logistic Regression)"]
    P3["3.0 Response Generation\n& Confidence Fallback"]
    P4["4.0 Knowledge Base\nSearch Engine"]
    P5["5.0 Weather Fetch &\nFarming Advisory"]
    P6["6.0 History & Settings\nPersistence"]

    D1[("D1: Intents & Guides JSON")]
    D2[("D2: Trained Joblib Models")]
    D3[("D3: SQLite Database")]
    EXT["OpenWeatherMap API"]

    U --> P1 --> P2 --> P3
    D2 --> P2
    D1 --> P3
    P3 --> U
    P3 --> P6

    U --> P4
    D1 --> P4
    P4 --> U

    U --> P5
    P5 <--> EXT
    P5 --> U

    U <--> P6
    P6 <--> D3
```

---

## 3. UML Diagrams

### 3.1 Use Case Diagram
```mermaid
flowchart LR
    Farmer(("Farmer"))
    Admin(("Student / Developer"))

    subgraph App["Smart Farming Assistant Chatbot"]
        UC1(["Ask Farming Question"])
        UC2(["View Crop & Soil Guidance"])
        UC3(["Check Plant Disease Info"])
        UC4(["View Weather & Advisories"])
        UC5(["Explore Govt Schemes"])
        UC6(["Search / Clear Chat History"])
        UC7(["Switch Language (EN/KN/HI)"])
        UC8(["Use Optional Voice Input"])
        UC9(["Train & Evaluate ML Model"])
    end

    Farmer --- UC1 & UC2 & UC3 & UC4 & UC5 & UC6 & UC7 & UC8
    Admin --- UC9
```

### 3.2 Class Diagram
```mermaid
classDiagram
    class SmartFarmingApp {
        +lang: str
        +font_name: str
        +db: DatabaseManager
        +chatbot: SmartFarmingChatbot
        +kb: KnowledgeBase
        +weather_service: WeatherService
        +voice_service: VoiceService
        +build() ScreenManager
        +navigate(screen_name)
        +set_language(lang_code)
    }

    class SmartFarmingChatbot {
        +model: LogisticRegression
        +vectorizer: FeatureUnion
        +responses_map: dict
        +metrics: dict
        +load_resources()
        +predict_intent(user_text) dict
        +get_response(user_text, preferred_language, save_to_db) dict
    }

    class DatabaseManager {
        +db_path: Path
        +init_db()
        +save_message(...) int
        +get_history(limit, search_query, intent_filter) list
        +get_distinct_intents() list
        +clear_history() int
        +set_preference(key, value)
        +get_preference(key, default) str
    }

    class KnowledgeBase {
        +crops: list
        +diseases: list
        +soil_guides: list
        +schemes: list
        +get_crops(lang, query) list
        +get_diseases(lang, query) list
        +get_soil_guides(lang) list
        +get_schemes(lang, query) list
    }

    class WeatherService {
        +api_key: str
        +get_weather(city, api_key) dict
        -_fetch_forecast(city, api_key) list
        -_demo_weather(city, reason) dict
    }

    SmartFarmingApp --> SmartFarmingChatbot
    SmartFarmingApp --> DatabaseManager
    SmartFarmingApp --> KnowledgeBase
    SmartFarmingApp --> WeatherService
    SmartFarmingChatbot --> DatabaseManager
```

### 3.3 Sequence Diagram — Asking the AI Chatbot
```mermaid
sequenceDiagram
    actor Farmer
    participant UI as ChatbotScreen
    participant Bot as SmartFarmingChatbot
    participant Pre as text_preprocessor
    participant ML as TF-IDF + LogReg
    participant DB as SQLite Database

    Farmer->>UI: Type question & press Send
    UI->>UI: Render user green bubble
    UI->>Bot: get_response(text, lang)
    Bot->>Pre: detect_language(text) & preprocess_text(text)
    Pre-->>Bot: cleaned tokens, script lang
    Bot->>ML: transform() & predict_proba()
    ML-->>Bot: best intent + confidence
    alt confidence >= 0.22
        Bot->>Bot: Lookup EN/KN/HI answer
    else confidence < 0.22
        Bot->>Bot: Select polite fallback reply
    end
    Bot->>DB: save_message(user, bot, intent, conf, lang, timestamp)
    DB-->>Bot: row_id
    Bot-->>UI: response dict
    UI->>UI: Render assistant white bubble & scroll down
```

### 3.4 Activity Diagram — App Navigation Flow
```mermaid
stateDiagram-v2
    [*] --> HomeDashboard
    HomeDashboard --> ChatbotScreen : Ask AI
    HomeDashboard --> CropGuidanceScreen : Crops & Soil
    HomeDashboard --> DiseaseScreen : Diseases
    HomeDashboard --> WeatherScreen : Weather
    HomeDashboard --> SchemesScreen : Govt Schemes
    HomeDashboard --> HistoryScreen : History
    HomeDashboard --> SettingsScreen : Settings
    SettingsScreen --> HomeDashboard : Save / Switch Language
    ChatbotScreen --> HomeDashboard : Back
    CropGuidanceScreen --> HomeDashboard : Back
    DiseaseScreen --> HomeDashboard : Back
    WeatherScreen --> HomeDashboard : Back
    SchemesScreen --> HomeDashboard : Back
    HistoryScreen --> HomeDashboard : Back
```

---

## 4. Entity-Relationship (ER) Diagram — SQLite Database

```mermaid
erDiagram
    CHAT_HISTORY {
        INTEGER id PK "AUTOINCREMENT"
        TEXT user_message "NOT NULL"
        TEXT bot_response "NOT NULL"
        TEXT intent "NOT NULL"
        REAL confidence "DEFAULT 0.0"
        TEXT language "en | kn | hi"
        TEXT timestamp "YYYY-MM-DD HH:MM:SS"
    }

    USER_PREFERENCES {
        TEXT key PK "language | city | openweather_api_key | voice_enabled"
        TEXT value "NOT NULL"
        TEXT updated_at "YYYY-MM-DD HH:MM:SS"
    }
```
