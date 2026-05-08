# SpeakBetter — Codebase Reference

> **Speaking Improvement & Toastmasters Companion App**
> A full-stack application with a Streamlit prototype, FastAPI REST backend, and native iOS (SwiftUI) client.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Architecture](#2-architecture)
3. [Directory Structure](#3-directory-structure)
4. [Streamlit Prototype (Root)](#4-streamlit-prototype-root)
5. [FastAPI Backend (`backend/`)](#5-fastapi-backend)
6. [iOS App (`ios/`)](#6-ios-app)
7. [Shared Services Layer](#7-shared-services-layer)
8. [Database Schema](#8-database-schema)
9. [API Endpoints](#9-api-endpoints)
10. [Data Flow](#10-data-flow)
11. [Configuration & Environment](#11-configuration--environment)
12. [How to Run](#12-how-to-run)
13. [Key Algorithms](#13-key-algorithms)
14. [Toastmasters Pathways Data](#14-toastmasters-pathways-data)

---

## 1. Project Overview

**SpeakBetter** helps users improve public speaking through:

| Feature | Description |
|---------|-------------|
| **Speech Analysis** | Upload audio or paste text → transcription → filler word detection, WPM, vocabulary variety, pause analysis |
| **Progress Dashboard** | Trend charts (filler rate, WPM, vocab score), personal bests, session history |
| **AI Coaching** | Rule-based tips (with Claude API placeholder) targeting fillers, pace, vocabulary, structure, confidence |
| **Pathways Tracker** | All 11 Toastmasters Pathways with project-level completion tracking |
| **Meeting Companion** | Speech timer (green/yellow/red), Table Topics generator, Ah Counter, role assignments |
| **Speech Prep** | Outline builder (hook → 3 points → conclusion → CTA), practice countdown timer, word count estimator |

**Stage:** Streamlit prototype complete with demo data. FastAPI backend extracted. iOS SwiftUI client scaffolded.

---

## 2. Architecture

```
┌─────────────────────┐     ┌──────────────────────┐
│   iOS SwiftUI App   │────▶│  FastAPI REST Backend │
│  (speachimprovement) │     │   (backend/main.py)   │
└─────────────────────┘     └──────────┬───────────┘
                                       │
┌─────────────────────┐                │
│  Streamlit Prototype │               │
│     (app.py)         │───┐           │
└─────────────────────┘   │           │
                          ▼           ▼
                   ┌──────────────────────┐
                   │  Shared Services     │
                   │  • transcription     │
                   │  • speech_analyzer   │
                   │  • ai_coach          │
                   │  • pathways_data     │
                   └──────────┬───────────┘
                              │
                   ┌──────────▼───────────┐
                   │   SQLite Database    │
                   │  (speaking_app.db)   │
                   └──────────────────────┘
```

**Three execution modes:**
1. **Streamlit** — `streamlit run app.py` (standalone prototype, imports services directly)
2. **FastAPI** — `uvicorn backend.main:app --reload` (REST API for iOS)
3. **iOS** — Xcode project at `ios/speachimprovement/` (calls FastAPI endpoints)

---

## 3. Directory Structure

```
ios-speaking-improvement-toastmaster/
├── app.py                          # Streamlit prototype (960 lines, 6 tabs)
├── config.py                       # Root config (API keys, thresholds, filler words)
├── database.py                     # SQLite ORM + demo data seeding
├── requirements.txt                # Streamlit deps (streamlit, plotly, pandas, python-dotenv)
├── .env.example                    # Template for secrets
├── .env                            # Actual secrets (gitignored)
├── PRD.md                          # Product Requirements Document
├── SKILL.md                        # Agent skill definition
├── SpeakBetter Prototype.html      # Static HTML export
│
├── services/                       # Shared Python services
│   ├── __init__.py
│   ├── transcription_service.py    # Whisper STT (mock + placeholder)
│   ├── speech_analyzer.py          # Filler detection, WPM, vocab, scoring
│   ├── ai_coach.py                 # Rule-based coaching + Claude placeholder
│   └── pathways_data.py            # All 11 Pathways, Table Topics, Meeting Roles
│
├── utils/
│   ├── __init__.py
│   └── helpers.py                  # format_duration, estimate_speaking_time, etc.
│
├── backend/                        # FastAPI REST API
│   ├── main.py                     # FastAPI app entry point
│   ├── config.py                   # Backend config (adds CORS_ORIGINS, APP_VERSION)
│   ├── database.py                 # Same SQLite layer (duplicated from root)
│   ├── requirements.txt            # FastAPI deps (fastapi, uvicorn, pydantic, etc.)
│   ├── .env
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── speech.py               # POST /api/speech/analyze, /analyze-text, /transcribe
│   │   ├── sessions.py             # GET /api/sessions/, /stats, /{id}
│   │   ├── coaching.py             # POST /api/coaching/{session_id}, /quick
│   │   ├── pathways.py             # GET/PUT /api/pathways/
│   │   ├── outlines.py             # CRUD /api/outlines/
│   │   └── meeting.py              # GET /api/meeting/topics, /roles, /timer-config
│   ├── services/                   # Duplicated from root services/
│   └── utils/                      # Duplicated from root utils/
│
└── ios/speachimprovement/          # iOS SwiftUI project
    ├── speachimprovement.xcodeproj
    ├── speachimprovement/
    │   ├── speachimprovementApp.swift   # @main App entry
    │   ├── ContentView.swift           # TabView root (6 tabs)
    │   ├── Info.plist
    │   ├── Assets.xcassets
    │   ├── Components/                 # (nested copy)
    │   ├── Models/                     # (nested copy)
    │   ├── Services/                   # (nested copy)
    │   └── Views/                      # (nested copy)
    ├── Models/
    │   └── Models.swift                # All Codable structs (Session, AnalysisResult, etc.)
    ├── Services/
    │   ├── APIService.swift            # HTTP client (@Observable, singleton)
    │   └── AudioRecorder.swift         # AVFoundation audio recording
    ├── Components/
    │   └── Components.swift            # ScoreGauge, FillerChartView, TrendChartView, TimerDisplayView
    └── Views/
        ├── RecordTab/
        ├── DashboardTab/
        ├── CoachingTab/
        ├── PathwaysTab/
        ├── MeetingTab/
        └── PrepTab/
```

> **Note:** `backend/services/`, `backend/utils/`, and `backend/database.py` are **duplicates** of the root-level files. They share identical code.

---

## 4. Streamlit Prototype (Root)

**Entry:** `app.py` — a single-file 960-line Streamlit app with 6 tabs.

### Tab 1: Record & Analyze
- File upload (WAV/MP3/M4A) → `transcribe_audio()` → `analyze_speech()` → save to DB
- **Quick Analyze** from pasted text (no audio needed)
- Displays: overall score, filler count, WPM gauge, vocabulary score, highlighted transcription, pause analysis
- Uses Plotly for filler bar chart and WPM gauge indicator

### Tab 2: Dashboard
- Summary metrics with deltas vs. first session
- Personal bests (closest-to-ideal WPM, fewest fillers, best vocab)
- Trend line charts: filler rate, WPM (with ideal range band), vocabulary score
- Aggregate filler breakdown bar chart (all sessions combined)
- Session history data table

### Tab 3: AI Coach
- Session selector → generates coaching feedback
- Displays: summary, overall score, focus areas, numbered tips in styled boxes
- Quick insights for latest session (filler rate, pace, vocabulary assessments)

### Tab 4: Pathways Tracker
- Dropdown to select from 11 Toastmasters paths
- Progress bar + checkbox per project, grouped by level (1–5)
- Auto-initializes path in DB on first view

### Tab 5: Meeting Companion (4 sub-tabs)
- **Speech Timer** — start/stop/reset with green/yellow/red color display, auto-refreshing
- **Table Topics** — random topic generator from 55 topics, expandable list
- **Ah Counter** — add speakers, +1 counters, summary table
- **Meeting Roles** — 10 TM roles with assignment text inputs

### Tab 6: Speech Prep (3 sub-tabs)
- **Outline Builder** — form with hook/3 points/conclusion/CTA, save/load/delete
- **Practice Timer** — countdown with progress bar, color transitions
- **Word Count** — paste text → word/char/sentence count, estimated speaking time, sentence length analysis

### Sidebar
- Quick stats (total sessions, latest WPM, latest fillers)
- Settings display (ideal WPM range, tracked filler words count)

---

## 5. FastAPI Backend

**Entry:** `backend/main.py` — FastAPI app with lifespan-based DB init.

### Setup
- **CORS** enabled for all origins (dev mode)
- **Lifespan:** `init_db()` + `seed_demo_data()` on startup
- **Health check:** `GET /` returns app name, version, status, docs URL

### Router Registration
| Prefix | Router | Tags |
|--------|--------|------|
| `/api/speech` | `speech.py` | Speech Analysis |
| `/api/sessions` | `sessions.py` | Sessions |
| `/api/coaching` | `coaching.py` | AI Coaching |
| `/api/pathways` | `pathways.py` | Pathways |
| `/api/outlines` | `outlines.py` | Speech Outlines |
| `/api/meeting` | `meeting.py` | Meeting Companion |

---

## 6. iOS App

**Project:** `ios/speachimprovement/` — SwiftUI with `@Observable` pattern (iOS 17+).

### Entry & Navigation
- `speachimprovementApp.swift` → `ContentView.swift`
- **ContentView** = `TabView` with 6 tabs: Record, Dashboard, Coach, Pathways, Meeting, Prep
- Uses `.tint(.indigo)` accent color

### Models (`Models.swift` — 280 lines)
All `Codable` + `Identifiable` structs with `CodingKeys` for snake_case ↔ camelCase mapping:

| Model | Purpose |
|-------|---------|
| `Session` | Speech session with computed `formattedDate`, `durationFormatted` |
| `SessionListResponse` | Paginated session list wrapper |
| `AnalysisResult` | Full analysis response (fillers, WPM, pauses, highlighted segments) |
| `PauseAnalysis` | Estimated pause metrics |
| `HighlightedSegment` | Text segment with `isFiller` flag |
| `DashboardStats` | Aggregate stats with personal bests |
| `PersonalBests` | Best WPM, fewest fillers, best vocab |
| `AggregateFiller` | Filler word + total count |
| `CoachingFeedback` | Summary, score, focus areas, tips, method |
| `PathwaySummary` / `PathwayDetail` / `PathwayProject` | Pathways hierarchy |
| `SpeechOutline` | Outline with word count + estimated time |
| `MeetingRole` / `TopicResponse` / `TopicsListResponse` | Meeting data |

### APIService (`APIService.swift` — 228 lines)
- Singleton `@Observable` class
- Base URL: `http://localhost:8000` (configurable per target environment)
- Methods map 1:1 to backend endpoints
- Multipart form upload for audio analysis
- Custom `APIError` enum with `invalidResponse` and `serverError(statusCode:)`

### AudioRecorder (`AudioRecorder.swift` — 83 lines)
- `@Observable` class wrapping `AVAudioRecorder`
- Records WAV at 44.1kHz, 16-bit, mono
- Exposes `isRecording`, `recordingDuration`, `audioLevel`
- Periodic timer updates (0.1s interval) for live metering

### Reusable Components (`Components.swift` — 201 lines)
| Component | Description |
|-----------|-------------|
| `ScoreGauge` | Circular progress gauge with animated fill + angular gradient |
| `FillerChartView` | Horizontal bar chart using Swift Charts |
| `TrendChartView` | Line chart for session metrics (filler rate / WPM / vocab) |
| `TimerDisplayView` | Large timer with green/yellow/red background transitions |

---

## 7. Shared Services Layer

### `transcription_service.py`
- **`transcribe_audio(bytes, filename)`** — routes to Whisper API or mock
- **Mock mode:** Returns random sample transcription, simulates duration at ~140 WPM
- **Whisper placeholder:** Code in docstring (uses `openai.audio.transcriptions.create`)
- 3 mock transcriptions covering communication, habits, and listening topics

### `speech_analyzer.py`
- **`analyze_speech(text, duration)`** — full analysis pipeline returning dict
- **`detect_fillers(text)`** — regex-based, processes multi-word fillers first to avoid double-counting
- **`vocabulary_variety(text)`** — unique words / total words ratio
- **`estimate_pauses(text, duration)`** — simulated from punctuation + speaking time estimates
- **`compute_overall_score(filler_rate, wpm, vocab)`** — weighted composite: 40% fillers, 30% WPM, 30% vocab
- **`highlight_fillers_in_text(text)`** — returns `[(text, is_filler)]` segments with overlap detection
- **`get_wpm_assessment(wpm)`** — human-readable pace assessment
- **`get_filler_rate_assessment(rate)`** — human-readable filler assessment

### `ai_coach.py`
- **`get_coaching_feedback(analysis)`** — routes to Claude API or rule-based engine
- **Rule-based engine** selects tips from 8 categories: `filler_reduction`, `pace_too_fast`, `pace_too_slow`, `pace_ideal`, `vocabulary_low`, `vocabulary_high`, `general_improvement`, `structure`, `confidence`
- Identifies top filler word and generates targeted advice
- Summary text varies by score tier (85+, 70+, 50+, <50)
- **Claude placeholder:** Code in docstring (uses `anthropic.messages.create`)

### `pathways_data.py`
- **`PATHWAYS`** dict — all 11 Toastmasters paths, each with ~11 projects across 5 levels
- **`TABLE_TOPICS`** list — 55 impromptu speaking topics
- **`MEETING_ROLES`** list — 10 TM meeting roles with descriptions

### `helpers.py`
| Function | Purpose |
|----------|---------|
| `format_duration(seconds)` | Seconds → `MM:SS` or `HH:MM:SS` |
| `estimate_speaking_time(word_count, wpm=140)` | Word count → estimated time dict |
| `format_date(date_str)` | `YYYY-MM-DD` → `Month DD, YYYY` |
| `percentage_change(old, new)` | Percentage change between values |
| `get_color_for_time(elapsed, green, yellow, red)` | Timer color logic |
| `get_score_color(score)` | Score → color mapping (green/blue/orange/red) |
| `truncate_text(text, max=100)` | Truncate with ellipsis |

---

## 8. Database Schema

**Engine:** SQLite (`speaking_app.db`), with `PRAGMA foreign_keys = ON`.

### Tables

```sql
sessions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    date            TEXT NOT NULL,
    duration_seconds REAL,
    audio_filename  TEXT,
    transcription   TEXT,
    filler_count    INTEGER DEFAULT 0,
    wpm             REAL DEFAULT 0,
    vocabulary_score REAL DEFAULT 0,
    notes           TEXT,
    created_at      TEXT DEFAULT (datetime('now'))
)

filler_details (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id  INTEGER NOT NULL,
    filler_word TEXT NOT NULL,
    count       INTEGER DEFAULT 0,
    FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
)

pathways_progress (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    path_name       TEXT NOT NULL,
    project_number  INTEGER NOT NULL,
    project_name    TEXT NOT NULL,
    completed       INTEGER DEFAULT 0,
    completed_date  TEXT,
    UNIQUE(path_name, project_number)
)

speech_outlines (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    opening     TEXT DEFAULT '',
    point1      TEXT DEFAULT '',
    point2      TEXT DEFAULT '',
    point3      TEXT DEFAULT '',
    conclusion  TEXT DEFAULT '',
    cta         TEXT DEFAULT '',
    created_at  TEXT DEFAULT (datetime('now'))
)
```

### Key DB Functions

| Function | Description |
|----------|-------------|
| `init_db()` | Creates all tables if not exist |
| `seed_demo_data()` | Seeds 10 sessions showing improvement over 90 days (only if empty) |
| `create_session(...)` | Insert session, returns `session_id` |
| `insert_filler_details(id, dict)` | Insert filler breakdown for a session |
| `get_all_sessions()` | All sessions, `ORDER BY date DESC` |
| `get_session(id)` | Single session by ID |
| `get_filler_details(id)` | Filler breakdown for a session |
| `get_aggregate_filler_details()` | Total fillers across all sessions, grouped |
| `upsert_pathways_project(...)` | Insert or update a pathway project |
| `get_pathways_progress(path_name)` | All projects for a path |
| `toggle_project_complete(...)` | Mark project complete/incomplete |
| `save_outline(...)` | Save speech outline, returns ID |
| `get_all_outlines()` / `get_outline(id)` / `delete_outline(id)` | Outline CRUD |

### Demo Data
- 10 sessions over 90 days showing realistic improvement:
  - Filler counts: 18 → 2 (decreasing)
  - WPM: 172 → 130 (approaching ideal range)
  - Vocab scores: 0.52 → 0.74 (improving)
  - Durations: 320–430 seconds
- Each session has a unique sample transcription with realistic filler words

---

## 9. API Endpoints

### Speech Analysis (`/api/speech`)

| Method | Path | Request | Response |
|--------|------|---------|----------|
| `POST` | `/transcribe` | `UploadFile (audio)` | `{text, duration_seconds, method}` |
| `POST` | `/analyze` | `UploadFile (audio) + Form (notes)` | `AnalysisResponse` |
| `POST` | `/analyze-text` | `{text, duration_seconds, notes}` | `AnalysisResponse` |

**`AnalysisResponse`** includes: `session_id`, `total_words`, `duration_*`, `filler_counts`, `total_fillers`, `filler_rate`, `wpm`, `vocabulary_score`, `pauses`, `overall_score`, `wpm_assessment`, `filler_assessment`, `transcription`, `highlighted_segments`

### Sessions (`/api/sessions`)

| Method | Path | Params | Response |
|--------|------|--------|----------|
| `GET` | `/` | `limit`, `offset` | Paginated session list |
| `GET` | `/stats` | — | Dashboard aggregates, personal bests, all sessions |
| `GET` | `/{session_id}` | — | Session + filler details + filler rate |

### Coaching (`/api/coaching`)

| Method | Path | Request | Response |
|--------|------|---------|----------|
| `POST` | `/{session_id}` | — | `{summary, overall_score, focus_areas, tips, method}` |
| `POST` | `/quick` | `{filler_rate, wpm, vocabulary_score, filler_counts}` | Same |

### Pathways (`/api/pathways`)

| Method | Path | Request | Response |
|--------|------|---------|----------|
| `GET` | `/` | — | All 11 paths with progress |
| `GET` | `/{path_name}` | — | Path detail with all projects |
| `PUT` | `/{path_name}/{project_number}` | `{completed: bool}` | Toggle result |

### Outlines (`/api/outlines`)

| Method | Path | Request | Response |
|--------|------|---------|----------|
| `GET` | `/` | — | All outlines with word count + est. time |
| `POST` | `/` | `{title, opening, point1-3, conclusion, cta}` | `{id, title, message}` |
| `GET` | `/{outline_id}` | — | Full outline |
| `DELETE` | `/{outline_id}` | — | `{message}` |

### Meeting (`/api/meeting`)

| Method | Path | Params | Response |
|--------|------|--------|----------|
| `GET` | `/topics` | `?random=true` | Single topic or all 55 topics |
| `GET` | `/roles` | — | 10 meeting roles |
| `GET` | `/timer-config` | — | Green/yellow/red thresholds |

---

## 10. Data Flow

### Speech Analysis Pipeline
```
Audio Upload                 Text Paste
     │                           │
     ▼                           │
transcribe_audio()               │
  ├─ Whisper API (if key set)    │
  └─ Mock transcription          │
     │                           │
     ▼                           ▼
analyze_speech(text, duration)
  ├─ detect_fillers()        → filler_counts dict
  ├─ WPM calculation         → words / minutes
  ├─ vocabulary_variety()    → unique/total ratio
  ├─ estimate_pauses()       → pause metrics
  └─ compute_overall_score() → 0-100 weighted score
     │
     ▼
create_session() + insert_filler_details()  → SQLite
     │
     ▼
Return AnalysisResponse to UI
```

### Scoring Formula
```
overall_score = (filler_score × 0.4) + (wpm_score × 0.3) + (vocab_score × 0.3)

filler_score  = max(0, 100 - filler_rate × 10)        # 0 fillers/min = 100
wpm_score     = 100 if in [120, 150], else penalty 1.5× deviation
vocab_score   = min(100, (vocab_ratio / 0.7) × 100)   # 0.7+ ratio = 100
```

---

## 11. Configuration & Environment

### `.env` (gitignored)
```
OPENAI_API_KEY=your-openai-api-key-here    # For Whisper STT
CLAUDE_API_KEY=your-claude-api-key-here    # For AI coaching
```

### `config.py` Constants
| Constant | Value | Purpose |
|----------|-------|---------|
| `IDEAL_WPM_MIN` | 120 | Lower bound of ideal speaking pace |
| `IDEAL_WPM_MAX` | 150 | Upper bound of ideal speaking pace |
| `FILLER_WORDS` | 9 words | `um, uh, like, so, you know, basically, actually, right, i mean` |
| `GREEN_TIME` | 300s (5 min) | Timer green threshold |
| `YELLOW_TIME` | 360s (6 min) | Timer yellow threshold |
| `RED_TIME` | 420s (7 min) | Timer red threshold |

### Backend-specific (`backend/config.py`)
- Adds `APP_VERSION = "1.0.0"`
- Adds `CORS_ORIGINS = ["http://localhost:3000", "http://localhost:8080", "*"]`

---

## 12. How to Run

### Streamlit Prototype
```bash
cd ios-speaking-improvement-toastmaster
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Add your API keys
streamlit run app.py
```

### FastAPI Backend (for iOS)
```bash
cd backend
pip install -r requirements.txt
cp ../.env.example .env  # Add your API keys
uvicorn main:app --reload
# API docs at http://localhost:8000/docs
```

### iOS App
1. Open `ios/speachimprovement/speachimprovement.xcodeproj` in Xcode
2. Ensure FastAPI backend is running on `localhost:8000`
3. Build and run on Simulator or device

---

## 13. Key Algorithms

### Filler Detection (`detect_fillers`)
1. Process **multi-word fillers first** (`you know`, `i mean`) using `\b` regex boundaries
2. Remove matched multi-word fillers from text to prevent double-counting
3. Then detect single-word fillers (`um`, `uh`, `like`, etc.)

### Filler Highlighting (`highlight_fillers_in_text`)
1. Find all filler positions using regex, sorted by length (longest first)
2. Check for overlaps between detected positions
3. Sort by position and build `(text, is_filler)` segments

### Pause Estimation (`estimate_pauses`)
- Natural pauses = sentence count + comma count
- Estimated pause time = natural pauses × 0.8s
- Long pauses = (duration - speaking_time) / 3, where speaking_time = word_count × 0.4s

---

## 14. Toastmasters Pathways Data

### 11 Available Paths
1. Dynamic Leadership
2. Effective Coaching
3. Innovative Planning
4. Leadership Development
5. Motivational Strategies
6. Negotiating
7. Pathways Mentor
8. Persuasive Influence
9. Presentation Mastery
10. Strategic Relationships
11. Visionary Communication

Each path has ~11 projects across 5 levels. All paths share Level 1 projects: Ice Breaker, Evaluation and Feedback, Researching and Presenting.

### Table Topics
55 impromptu speaking topics ranging from "What is the best advice you have ever received?" to "Describe your idea of the perfect speech."

### Meeting Roles
10 roles: Toastmaster of the Day, General Evaluator, Timer, Ah Counter, Grammarian, Table Topics Master, Speech Evaluator, Sergeant at Arms, Vote Counter, Joke Master.

---

## Quick Reference Card

| What | Where |
|------|-------|
| Streamlit entry point | `app.py` |
| FastAPI entry point | `backend/main.py` |
| iOS entry point | `ios/.../speachimprovementApp.swift` |
| Database schema | `database.py` (lines 24–67) |
| Filler word list | `config.py` (line 22) |
| Scoring formula | `services/speech_analyzer.py` → `compute_overall_score()` |
| Coaching tips bank | `services/ai_coach.py` → `COACHING_TIPS` dict |
| All 11 Pathways | `services/pathways_data.py` → `PATHWAYS` dict |
| iOS API client | `ios/.../Services/APIService.swift` |
| iOS data models | `ios/.../Models/Models.swift` |
| API documentation | `http://localhost:8000/docs` (when backend running) |
