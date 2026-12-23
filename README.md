# PrepPilot – AI-Powered Placement Preparation Assistant

A **local-first** multi-agent placement preparation platform built with **React (Vite) + Plain CSS**, **FastAPI**, **MySQL 8.0 (`utf8mb4`)**, **LangGraph**, **Scikit-learn**, **ChromaDB**, **Groq LLM API**, local **`sentence-transformers`** embeddings, and local voice STT/TTS (**`faster-whisper` + `pyttsx3`**).

## Features Included (All 25 Phases)
- **Authentication & Profile:** JWT + Bcrypt signup/login, student profile with Tamil/English/Bilingual preference.
- **Resume Lab & RAG:** Safe PDF upload (`%PDF-` validation), `pypdf` extraction, taxonomy skill tagging, explainable 100-point ATS score, and ChromaDB Resume RAG Q&A.
- **Job Matcher:** Hybrid TF-IDF + canonical skill overlap + local `bge-m3` embeddings + Career Agent guidance.
- **6 LangGraph AI Agents (Groq API with `429` fallback & JSON repair):** Resume, MCQ, Roadmap, Company, Interview, and Career agents.
- **Practice Suites:** Resume-based MCQ Arena, Adaptive Timed Aptitude Test (server-side timer), Company Prep Bank, Text/Voice AI Mock Interview, Tamil + English Chatbot.
- **Voice I/O:** Browser `MediaRecorder` → `faster-whisper` (or optional Groq Whisper) + offline `pyttsx3` TTS.
- **Gamification & Tracking:** XP, Levels, 10 Badges, Daily Missions, Streaks, Leaderboard, Animated AI Mentor (plain CSS + local Lottie), Kanban Job Tracker, and Recharts Analytics.

## Quick Local Setup (Windows PowerShell)
```powershell
# 1. Run local setup (creates .venv, installs backend + React deps, creates .env)
.\scripts\setup_local.ps1

# 2. (Optional AI/RAG/Voice packages)
.\.venv\Scripts\Activate.ps1
pip install -r requirements-ai.txt

# 3. Edit .env with your GROQ_API_KEY and local MySQL credentials
# 4. Start MySQL 8.0 (or Docker Compose)
docker compose -f docker-compose.local.yml up -d

# 5. Create all 15 MySQL utf8mb4 tables & seed sample data
python scripts/init_db.py
python scripts/seed_data.py
python scripts/verify_local_health.py

# 6. Cache local multilingual embeddings once (optional)
python scripts/cache_embeddings.py

# 7. Launch FastAPI (:8000) + React Vite (:5173)
.\scripts\run_local.ps1
```

- **App UI:** `http://127.0.0.1:5173`
- **API Docs (Swagger):** `http://127.0.0.1:8000/docs`

## Running Tests
```powershell
# Fast unit + integration suite (runs offline with in-memory SQLite)
pytest tests/unit tests/integration/test_db_schema.py tests/integration/test_api_flow.py tests/integration/test_rag_pipeline.py -v

# Live Groq API test (requires GROQ_API_KEY)
pytest tests/integration/test_agents.py -m llm -v

# Local offline TTS test (requires pyttsx3)
pytest tests/integration/test_voice_local.py -m voice -v
```
