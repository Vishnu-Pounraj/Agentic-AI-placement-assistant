# PrepPilot – Local-First Master Execution Plan

> **Project Title:** PrepPilot – AI-Powered Placement Preparation Assistant  
> **Project Type:** AI / Machine Learning / Multi-Agent Application  
> **Execution Mode:** **Local-First App Stack + Groq API for LLM Inference** *(Everything runs locally on `localhost` except LLM calls via Groq API)*  
> **Core Stack:** Python 3.11+ · **React (Vite) + Plain CSS** · FastAPI · MySQL 8.0 (`utf8mb4`) · LangChain · LangGraph · Scikit-learn · **Groq API (`langchain-groq`)** · Local `sentence-transformers` (`bge-m3`) · ChromaDB · Faster-Whisper · pyttsx3 / Piper TTS

---

## Table of Contents

1. [Local-First Architecture Overview](#1-local-first-architecture-overview)
2. [Local Technology Stack & Hardware Profiles](#2-local-technology-stack--hardware-profiles)
3. [Folder & Repository Structure](#3-folder--repository-structure)
4. [Local Prerequisites & Environment Setup (Windows PowerShell)](#4-local-prerequisites--environment-setup-windows-powershell)
5. [Database Design – All 15 MySQL Tables (Complete DDL)](#5-database-design--all-15-mysql-tables-complete-ddl)
6. [Backend Architecture & FastAPI Endpoints](#6-backend-architecture--fastapi-endpoints)
7. [Multi-Agent Architecture (LangGraph – 6 Agents)](#7-multi-agent-architecture-langgraph--6-agents)
8. [ML, NLP, RAG & Local Voice Pipelines](#8-ml-nlp-rag--local-voice-pipelines)
9. [Frontend Architecture (React + Vite + Plain CSS)](#9-frontend-architecture-react--vite--plain-css)
10. [Gamification System Specification](#10-gamification-system-specification)
11. [25-Phase Execution Plan (Step-by-Step Checklist)](#11-25-phase-execution-plan-step-by-step-checklist)
12. [Recommended Milestone Build Order](#12-recommended-milestone-build-order)
13. [Testing & Verification Workload](#13-testing--verification-workload)
14. [Local Run Scripts & Daily Dev Workflow](#14-local-run-scripts--daily-dev-workflow)
15. [Common Pitfalls, Tamil Unicode & Groq API Tips](#15-common-pitfalls-tamil-unicode--groq-api-tips)
16. [Definition of Done (Final Demo Checklist)](#16-definition-of-done-final-demo-checklist)

---

## 1. Local-First Architecture Overview

Everything runs strictly on `localhost` with persistent local storage, using the **Groq API** strictly for ultra-fast LLM inference (no Ollama server needed, no heavy local GPU/VRAM required). No cloud vector DBs, no external CDN animations, and no cloud auth/storage are required.

```mermaid
flowchart TB
    subgraph Client["React (Vite) Frontend – Plain CSS (localhost:5173)"]
        UI["14 UI Pages + Custom CSS + Local Lottie Animations"]
        Mentor["Animated AI Mentor Widget"]
        AudioUI["Audio Recorder / Player"]
    end

    subgraph API["FastAPI Backend (localhost:8000)"]
        Auth["JWT Auth + Bcrypt"]
        Routers["REST API Routers"]
        Services["Business Services (ATS, XP, Streaks, Tracker, Analytics)"]
        WS["Voice STT/TTS Handler"]
    end

    subgraph Agents["LangGraph Multi-Agent Orchestrator"]
        Router["Supervisor / Router Node"]
        RA["Resume Agent"]
        MA["MCQ Agent"]
        RMA["Roadmap Agent"]
        CA["Company Agent"]
        IA["Interview Agent"]
        CRA["Career Agent"]
    end

    subgraph AIEngines["Groq LLM API + Local ML Engines"]
        Groq["Groq API (llama-3.3-70b-versatile / llama-3.1-8b-instant)"]
        Emb["Local Multilingual Embeddings (HuggingFace bge-m3)"]
        SK["Scikit-learn (TF-IDF, Cosine, Adaptive Selector)"]
        Whisper["Faster-Whisper (Local STT: EN + TA)"]
        TTS["pyttsx3 / Piper TTS (Local Offline TTS)"]
    end

    subgraph Storage["Local Persistent Storage"]
        MySQL[("MySQL 8.0 (utf8mb4, localhost:3306)")]
        Chroma[("ChromaDB (./data/chroma_db)")]
        Files[("Local Disk (./storage/resumes, ./storage/audio)")]
    end

    UI -->|HTTP/JSON + Bearer JWT| Routers
    AudioUI -->|Multipart Audio| WS
    Mentor --> Routers
    Routers --> Auth
    Routers --> Services
    Routers --> Router
    Router --> RA & MA & RMA & CA & IA & CRA
    RA & MA & RMA & CA & IA & CRA -->|HTTPS + GROQ_API_KEY| Groq
    RA & CRA --> Emb
    Emb --> Chroma
    Services --> SK
    Services --> MySQL
    Services --> Files
    WS --> Whisper & TTS
```

### Local-First Architecture Rules
- **LLM Inference via Groq API:** Use `langchain-groq` (`ChatGroq`) with `GROQ_API_KEY` loaded strictly from `.env` (never hardcode or expose it to React/browser!).
- **Local Embeddings (Groq has no Embeddings API):** Run `sentence-transformers` locally via `langchain-huggingface` (`BAAI/bge-m3` or lightweight `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`) and cache models locally.
- **No CDN assets:** Download all Lottie `.json` animation files and fonts into `./frontend/assets/`.
- **No cloud auth/email:** Use local JWT signing (`HS256` with local `SECRET_KEY`) and `bcrypt` password hashing.
- **No cloud storage:** Store uploaded PDFs under `./storage/resumes/<user_id>/<uuid>.pdf` and temporary voice files under `./storage/audio/`.
- **Graceful rate-limit handling:** Use retry with backoff and optional fallback from `llama-3.3-70b-versatile` to `llama-3.1-8b-instant` on HTTP `429` rate limits.

---

## 2. Local Technology Stack & Hardware Profiles

| Layer | Local Tool / Library | Purpose | Notes |
|---|---|---|---|
| **Language** | Python 3.11 | Core runtime | Best wheel compatibility for ML, Whisper, LangChain on Windows |
| **Frontend** | React 18/19 (Vite) + Plain CSS + `react-router-dom` + `recharts` + `lottie-react` | SPA UI, charts, timers, mic recording, reward animations | Zero Tailwind; CSS variables + `@keyframes` + local Lottie JSON |
| **Backend** | FastAPI + Uvicorn + Pydantic v2 | REST API, validation, async I/O | Auto docs at `/docs` |
| **Database** | MySQL 8.0 + SQLAlchemy 2.0 + PyMySQL + Alembic | Relational storage (15 tables) | Mandatory `utf8mb4` charset for Tamil text |
| **Auth** | `PyJWT` + `bcrypt` | Signup/Login, hashed passwords, JWT tokens | Pure local auth |
| **Agent Orchestration** | LangChain + LangGraph | Multi-agent state graph & workflows | Typed state + conditional routing |
| **LLM Inference** | Groq API (`langchain-groq`) | All 6 agents, RAG QA, Tamil+English chat | Ultra-fast LPU inference; zero local GPU needed |
| **Embeddings** | Local `sentence-transformers` (`BAAI/bge-m3`) | Resume RAG & semantic job matching | Runs locally via `langchain-huggingface`; handles Tamil + English |
| **Vector DB** | ChromaDB (PersistentClient) | Local per-user resume chunk retrieval | Stored in `./data/chroma_db` |
| **PDF Parsing** | `pypdf` (with optional `pdfplumber` fallback) | Extract text cleanly from resume PDFs | Enforce PDF type & size limits |
| **ML / NLP** | `scikit-learn`, `numpy`, `pandas`, `rapidfuzz` | ATS scoring, TF-IDF matching, adaptive aptitude | Fast CPU inference |
| **Voice STT** | `faster-whisper` (local default) / Groq `whisper-large-v3-turbo` (optional) | Speech-to-text (English + Tamil) | Local CPU/CUDA or ultra-fast Groq audio API |
| **Voice TTS** | `pyttsx3` (default) / `piper-tts` (optional neural) | Text-to-speech offline | Avoid `edge-tts` if strictly offline |
| **Testing** | `pytest`, `httpx`, `pytest-cov` | Unit, API, agent, DB & integration tests | Separate test DB or transaction rollback |

### Recommended Groq LLM & Local Embedding Profiles

| Use Case | Recommended Model | Provider | Why |
|---|---|---|---|
| **Primary Agents (MCQ, Roadmap, Company, Interview, Career, RAG)** | `llama-3.3-70b-versatile` | Groq API | Strong reasoning, structured JSON, tool calling, very fast |
| **Fast / Lightweight / Rate-Limit Fallback** | `llama-3.1-8b-instant` | Groq API | Ultra-low latency for mentor tips, routing, & fallback on `429` |
| **Multilingual (Tamil + English) Alternative** | `qwen/qwen3-32b` | Groq API | Great option to benchmark for Tamil explanations & coding tasks |
| **Local Embeddings (Recommended)** | `BAAI/bge-m3` | Local (`sentence-transformers`) | Strong multilingual (Tamil + English) retrieval in ChromaDB |
| **Local Embeddings (Low RAM Laptops, 8 GB)** | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | Local (`sentence-transformers`) | Fast, tiny memory footprint (~470 MB), supports Tamil + English |
| **Local STT Model** | `small` (`int8`) or `base` (`int8`) | Local (`faster-whisper`) | Offline English + Tamil transcription |

> **Tip:** Groq's active model list can change over time. Verify available IDs anytime via `GET https://api.groq.com/openai/v1/models` with your `GROQ_API_KEY`. Note that **Groq does not offer an embeddings endpoint**, which is why embeddings stay local via `sentence-transformers`!

---

## 3. Folder & Repository Structure

```text
brunda_hasini/
├── PREPPILOT_LOCAL_EXECUTION_PLAN.md
├── .env.example
├── .env                          # Local secrets/config (gitignored)
├── .gitignore
├── requirements-backend.txt
├── requirements-ai.txt           # Optional split for heavy ML/voice packages
├── docker-compose.local.yml      # Optional: local MySQL container only
│
├── scripts/
│   ├── setup_local.ps1           # Creates venv, installs deps, checks MySQL & Groq API key
│   ├── cache_embeddings.py       # Pre-downloads local HuggingFace embedding model
│   ├── init_db.py                # Creates MySQL tables & seeds initial data
│   ├── seed_data.py              # Seeds company questions, aptitude bank, sample JDs, badges
│   ├── run_local.ps1             # Starts FastAPI (:8000) + React Vite (:5173) locally
│   └── verify_local_health.py    # Pings MySQL, Groq API, ChromaDB, Embeddings, Whisper, TTS
│
├── backend/
│   ├── app/
│   │   ├── main.py               # FastAPI app, CORS, router registration, lifespan
│   │   ├── core/
│   │   │   ├── config.py         # Pydantic Settings loaded from .env
│   │   │   ├── database.py       # SQLAlchemy engine, SessionLocal, Base
│   │   │   ├── security.py       # Bcrypt hashing, JWT create/verify
│   │   │   ├── exceptions.py     # Global error handlers
│   │   │   └── logging_config.py # Local rotating file logs (./logs/)
│   │   ├── models/               # SQLAlchemy ORM models (15 tables)
│   │   │   ├── __init__.py
│   │   │   ├── user.py           # users, student_profiles
│   │   │   ├── resume.py         # resumes, resume_skills
│   │   │   ├── job.py            # job_descriptions, job_matches, applications
│   │   │   ├── assessment.py     # mcq_questions, quiz_results, company_questions, interview_results
│   │   │   └── gamification.py   # daily_tasks, xp_history, achievements, study_progress
│   │   ├── schemas/              # Pydantic request/response DTOs
│   │   ├── routers/
│   │   │   ├── health.py
│   │   │   ├── auth.py           # Signup, Login, Me
│   │   │   ├── profile.py        # Student profile CRUD
│   │   │   ├── resume.py         # Upload PDF, extract, ATS score, list/view
│   │   │   ├── jobs.py           # Job descriptions CRUD & JD matching
│   │   │   ├── rag.py            # Resume-based RAG Q&A
│   │   │   ├── roadmap.py        # Personalized study plan & progress updates
│   │   │   ├── mcq.py            # Generate & submit resume-based MCQs
│   │   │   ├── aptitude.py       # Adaptive timed aptitude session & scoring
│   │   │   ├── company.py        # Company prep agent & question bank
│   │   │   ├── interview.py      # AI mock interview start/answer/evaluate
│   │   │   ├── chat.py           # Tamil + English chatbot & mentor message
│   │   │   ├── voice.py          # STT upload & TTS synthesis endpoints
│   │   │   ├── gamification.py   # XP, levels, badges, daily missions, streaks, leaderboard
│   │   │   ├── tracker.py        # Job application tracker CRUD
│   │   │   └── analytics.py      # Aggregated metrics & chart datasets
│   │   ├── services/
│   │   │   ├── pdf_service.py    # PyPDF text extraction + cleanup
│   │   │   ├── skill_extractor.py# Local skill taxonomy + regex/fuzzy matching
│   │   │   ├── ats_service.py    # Deterministic ATS-style scoring algorithm
│   │   │   ├── matching_service.py # TF-IDF + cosine + embedding hybrid job matching
│   │   │   ├── rag_service.py    # Chunking, ChromaDB indexing, retrieval
│   │   │   ├── aptitude_engine.py# Adaptive difficulty selector + timer verification
│   │   │   ├── voice_service.py  # faster-whisper STT + pyttsx3/Piper TTS
│   │   │   ├── gamification_service.py # XP awards, level calc, badge triggers, streaks
│   │   │   └── analytics_service.py    # SQL aggregations for dashboards
│   │   └── agents/
│   │       ├── llm_factory.py    # Groq ChatGroq + Local HF Embeddings + retry/fallback/JSON parser
│   │       ├── state.py          # PrepPilotState TypedDict for LangGraph
│   │       ├── graph.py          # Main LangGraph supervisor + 6-agent workflow
│   │       ├── prompts/          # Versioned prompt templates (EN + TA)
│   │       │   ├── resume_prompts.py
│   │       │   ├── mcq_prompts.py
│   │       │   ├── roadmap_prompts.py
│   │       │   ├── company_prompts.py
│   │       │   ├── interview_prompts.py
│   │       │   ├── career_prompts.py
│   │       │   └── mentor_prompts.py
│   │       └── nodes/
│   │           ├── resume_agent.py
│   │           ├── mcq_agent.py
│   │           ├── roadmap_agent.py
│   │           ├── company_agent.py
│   │           ├── interview_agent.py
│   │           └── career_agent.py
│   └── alembic/                  # Optional DB migrations
│
├── frontend/                     # React (Vite) + Plain CSS (NO Tailwind)
│   ├── package.json
│   ├── vite.config.js            # Dev proxy /api -> http://127.0.0.1:8000
│   ├── index.html
│   ├── public/
│   │   └── lottie/               # Local JSON animations (mentor, confetti, badge, streak, trophy)
│   └── src/
│       ├── main.jsx
│       ├── App.jsx               # React Router routes + ProtectedRoute auth guard
│       ├── context/
│       │   └── AuthContext.jsx   # JWT + user state persisted in localStorage
│       ├── api/
│       │   └── client.js         # Fetch wrapper with Bearer JWT & error handling
│       ├── styles/
│       │   ├── variables.css     # Color tokens, typography (incl. Nirmala UI for Tamil), spacing
│       │   ├── global.css        # Reset, layout shell, sidebar, cards, buttons, forms
│       │   ├── animations.css    # @keyframes for AI Mentor, XP bar, badge pop, confetti
│       │   └── pages.css         # Page-specific layout helpers (grid, Kanban, chat bubbles)
│       ├── components/
│       │   ├── Layout.jsx        # Sidebar nav, top bar, backend status pill, logout
│       │   ├── ProtectedRoute.jsx
│       │   ├── MentorWidget.jsx  # Animated AI Mentor (local Lottie + CSS float)
│       │   ├── StatCard.jsx
│       │   ├── ProgressBar.jsx
│       │   └── AudioRecorder.jsx # Native MediaRecorder API for voice STT
│       └── pages/
│           ├── DashboardPage.jsx
│           ├── AuthPage.jsx
│           ├── ProfilePage.jsx
│           ├── ResumeLabPage.jsx
│           ├── JobMatcherPage.jsx
│           ├── RoadmapPage.jsx
│           ├── McqArenaPage.jsx
│           ├── AptitudeTestPage.jsx
│           ├── CompanyPrepPage.jsx
│           ├── MockInterviewPage.jsx
│           ├── BilingualChatPage.jsx
│           ├── GamificationPage.jsx
│           ├── LeaderboardPage.jsx
│           ├── JobTrackerPage.jsx
│           └── AnalyticsPage.jsx
│
├── data/
│   ├── chroma_db/                # Local persistent ChromaDB (gitignored)
│   ├── skills_taxonomy.json      # Curated CS/IT/Data/Core skill dictionary + synonyms
│   ├── badges_catalog.json       # Achievement definitions & unlock rules
│   ├── seed_company_questions.json # Sample TCS/Infosys/Zoho/Amazon/etc. questions
│   ├── seed_aptitude_bank.json   # Quant/Logical/Verbal tagged by difficulty (1–5)
│   └── seed_job_descriptions.json# Sample placement JDs for immediate local testing
│
├── storage/
│   ├── resumes/                  # Uploaded student PDFs (gitignored)
│   └── audio/                    # Temp voice I/O WAV files (gitignored)
│
├── logs/                         # Local rotating logs (gitignored)
│
└── tests/
    ├── conftest.py               # Test fixtures, TestClient, mock/real Groq flags
    ├── unit/
    │   ├── test_auth_security.py
    │   ├── test_pdf_and_ats.py
    │   ├── test_job_matching.py
    │   ├── test_adaptive_aptitude.py
    │   └── test_gamification.py
    ├── integration/
    │   ├── test_db_schema.py
    │   ├── test_api_flow.py
    │   ├── test_rag_pipeline.py
    │   ├── test_agents.py        # Marked @pytest.mark.llm for live Groq API runs
    │   └── test_voice_local.py   # Marked @pytest.mark.voice for local audio runs
    └── e2e_checklist.md
```

---

## 4. Local Prerequisites & Environment Setup (Windows PowerShell)

### 4.1 Install Local System Software & Get Groq API Key
1. **Python 3.11.x** (verify `python --version`).
2. **MySQL Server 8.0** (either native Windows installer + MySQL Workbench, **or** Docker Desktop with `docker-compose.local.yml`).
3. **Groq API Key** — Create a key in the Groq Console (`https://console.groq.com`) and store it as `GROQ_API_KEY` in `.env` (never commit `.env` to Git!).
4. **FFmpeg** (recommended for converting browser-recorded WebM/OGG audio to 16 kHz WAV for `faster-whisper`).
5. **Visual C++ Redistributable** (usually already present; needed if any native wheel requires it).

### 4.2 Pre-Download Local Embedding Model (One-Time Download)
Because Groq provides LLM inference (and optional Whisper STT) but **not** embeddings, cache your local embedding model once after installing Python packages:
```powershell
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-m3')"
```
*(For 8 GB RAM laptops, use `'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'` instead.)*

### 4.3 Create Python Virtual Environment & Install Packages
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-backend.txt -r requirements-ai.txt
cd frontend
npm install
cd ..
```

### 4.4 Split Dependency Files (Recommended)
- **`requirements-backend.txt`**: `fastapi`, `uvicorn[standard]`, `sqlalchemy>=2.0`, `pymysql`, `cryptography`, `alembic`, `pydantic>=2.0`, `pydantic-settings`, `email-validator`, `python-dotenv`, `pyjwt`, `bcrypt`, `python-multipart`, `pypdf`, `rapidfuzz`, `scikit-learn`, `pandas`, `numpy`, `httpx`, `pytest`, `pytest-cov`
- **`frontend/package.json`** *(React + Plain CSS, no Tailwind)*: `react`, `react-dom`, `react-router-dom`, `recharts`, `lottie-react`, `vite`, `@vitejs/plugin-react`
- **`requirements-ai.txt`**: `langchain`, `langchain-community`, `langchain-groq`, `langchain-huggingface`, `langchain-chroma`, `langgraph`, `chromadb`, `sentence-transformers`, `faster-whisper`, `pyttsx3`, `soundfile`

### 4.5 Local `.env.example`
```env
# App Mode
APP_ENV=local
APP_DEBUG=true
SECRET_KEY=replace-with-a-64-char-random-local-secret
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Backend & Frontend URLs
BACKEND_HOST=127.0.0.1
BACKEND_PORT=8000
API_BASE_URL=http://127.0.0.1:8000

# MySQL (Local, mandatory utf8mb4 for Tamil + English)
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=preppilot_user
MYSQL_PASSWORD=preppilot_local_pass
MYSQL_DATABASE=preppilot_db
DATABASE_URL=mysql+pymysql://preppilot_user:preppilot_local_pass@127.0.0.1:3306/preppilot_db?charset=utf8mb4

# Groq API (LLM Inference – keep secret in .env, never commit!)
GROQ_API_KEY=gsk_replace_with_your_groq_api_key
GROQ_PRIMARY_MODEL=llama-3.3-70b-versatile
GROQ_FAST_MODEL=llama-3.1-8b-instant
GROQ_MULTILINGUAL_MODEL=qwen/qwen3-32b
GROQ_TIMEOUT_SECONDS=45
GROQ_MAX_RETRIES=2
GROQ_TEMPERATURE=0.2

# Local Embeddings (Groq does not provide embeddings API)
LOCAL_EMBED_MODEL=BAAI/bge-m3
EMBED_DEVICE=cpu

# Local Vector Store & File Storage
CHROMA_PERSIST_DIR=./data/chroma_db
ANONYMIZED_TELEMETRY=False
RESUME_UPLOAD_DIR=./storage/resumes
AUDIO_TEMP_DIR=./storage/audio
MAX_RESUME_SIZE_MB=5

# Voice (Local STT + TTS default; optional Groq STT)
STT_PROVIDER=local                      # 'local' (faster-whisper) or 'groq' (whisper-large-v3-turbo)
GROQ_WHISPER_MODEL=whisper-large-v3-turbo
WHISPER_MODEL_SIZE=small
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8
TTS_ENGINE=pyttsx3
TTS_RATE=170

# Optional: force HuggingFace local cache after first download
HF_HUB_OFFLINE=0
```

### 4.6 Optional Local MySQL via Docker (`docker-compose.local.yml`)
If you prefer not to install MySQL Server directly on Windows:
```yaml
services:
  mysql:
    image: mysql:8.0
    container_name: preppilot_mysql
    restart: unless-stopped
    environment:
      MYSQL_ROOT_PASSWORD: root_local_password
      MYSQL_DATABASE: preppilot_db
      MYSQL_USER: preppilot_user
      MYSQL_PASSWORD: preppilot_local_pass
    command: --character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci
    ports:
      - "3306:3306"
    volumes:
      - preppilot_mysql_data:/var/lib/mysql
volumes:
  preppilot_mysql_data:
```

---

## 5. Database Design – All 15 MySQL Tables (Complete DDL)

> **Critical:** Every table uses `CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci` so **Tamil + English** chatbot logs, questions, feedback, and student names store cleanly without `???` corruption.

```sql
CREATE DATABASE IF NOT EXISTS preppilot_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE preppilot_db;

-- 1. Users
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(191) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('student', 'admin') NOT NULL DEFAULT 'student',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Student Profiles
CREATE TABLE student_profiles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    college VARCHAR(180),
    degree VARCHAR(100),
    branch VARCHAR(100),
    graduation_year SMALLINT,
    cgpa DECIMAL(4,2),
    target_role VARCHAR(120),
    target_companies JSON,
    preferred_language ENUM('en', 'ta', 'bilingual') NOT NULL DEFAULT 'bilingual',
    xp_total INT NOT NULL DEFAULT 0,
    current_level INT NOT NULL DEFAULT 1,
    current_streak INT NOT NULL DEFAULT 0,
    longest_streak INT NOT NULL DEFAULT 0,
    last_active_date DATE NULL,
    bio TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_profile_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_profiles_xp (xp_total DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Resumes
CREATE TABLE resumes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    stored_path VARCHAR(500) NOT NULL,
    extracted_text LONGTEXT,
    ats_score DECIMAL(5,2) DEFAULT 0.00,
    ats_breakdown_json JSON,
    ai_summary TEXT,
    is_indexed_rag BOOLEAN NOT NULL DEFAULT FALSE,
    chroma_collection VARCHAR(120),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_resumes_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_resumes_user_active (user_id, is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Resume Skills
CREATE TABLE resume_skills (
    id INT AUTO_INCREMENT PRIMARY KEY,
    resume_id INT NOT NULL,
    skill_name VARCHAR(100) NOT NULL,
    category ENUM('programming', 'framework', 'database', 'ml_ai', 'cloud_devops', 'cs_core', 'soft_skill', 'other') DEFAULT 'other',
    proficiency_hint ENUM('mentioned', 'intermediate', 'strong') DEFAULT 'mentioned',
    frequency INT NOT NULL DEFAULT 1,
    CONSTRAINT fk_rskills_resume FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE CASCADE,
    UNIQUE KEY uq_resume_skill (resume_id, skill_name),
    INDEX idx_rskills_name (skill_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Job Descriptions
CREATE TABLE job_descriptions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,                        -- NULL means shared seeded JD
    company_name VARCHAR(150) NOT NULL,
    role_title VARCHAR(150) NOT NULL,
    location VARCHAR(120),
    experience_level VARCHAR(60) DEFAULT 'Fresher / Entry',
    description_text LONGTEXT NOT NULL,
    required_skills_json JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_jd_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_jd_company_role (company_name, role_title)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Job Matches
CREATE TABLE job_matches (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    resume_id INT NOT NULL,
    job_description_id INT NOT NULL,
    match_score DECIMAL(5,2) NOT NULL,       -- Hybrid TF-IDF + embedding + skill score
    tfidf_score DECIMAL(5,2) DEFAULT 0.00,
    semantic_score DECIMAL(5,2) DEFAULT 0.00,
    skill_overlap_score DECIMAL(5,2) DEFAULT 0.00,
    matched_skills_json JSON,
    missing_skills_json JSON,
    career_recommendations TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_jmatch_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_jmatch_resume FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE CASCADE,
    CONSTRAINT fk_jmatch_jd FOREIGN KEY (job_description_id) REFERENCES job_descriptions(id) ON DELETE CASCADE,
    INDEX idx_jmatch_user (user_id, created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. MCQ Questions (supports both resume-based MCQs & adaptive aptitude bank)
CREATE TABLE mcq_questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,                        -- NULL for shared aptitude bank
    resume_id INT NULL,
    source_type ENUM('resume_mcq', 'aptitude', 'topic_practice') NOT NULL DEFAULT 'resume_mcq',
    topic VARCHAR(120) NOT NULL,
    difficulty TINYINT NOT NULL DEFAULT 2,   -- 1 (Easy) to 5 (Hard) for adaptive engine
    question_text TEXT NOT NULL,
    options_json JSON NOT NULL,              -- {"A": "...", "B": "...", "C": "...", "D": "..."}
    correct_option CHAR(1) NOT NULL,         -- 'A' | 'B' | 'C' | 'D'
    explanation TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_mcq_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_mcq_resume FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE SET NULL,
    INDEX idx_mcq_source_topic_diff (source_type, topic, difficulty)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. Quiz Results (covers resume MCQ quizzes & adaptive aptitude runs)
CREATE TABLE quiz_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    resume_id INT NULL,
    quiz_type ENUM('resume_mcq', 'aptitude', 'topic_practice') NOT NULL,
    topic VARCHAR(120),
    total_questions INT NOT NULL,
    correct_answers INT NOT NULL,
    score_percent DECIMAL(5,2) NOT NULL,
    avg_difficulty DECIMAL(3,2) DEFAULT 2.00,
    time_taken_seconds INT DEFAULT 0,
    details_json JSON,                       -- Per-question answer log & difficulty path
    xp_awarded INT NOT NULL DEFAULT 0,
    taken_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_qres_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_qres_resume FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE SET NULL,
    INDEX idx_qres_user_type (user_id, quiz_type, taken_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 9. Company Questions
CREATE TABLE company_questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    company_name VARCHAR(150) NOT NULL,
    role_title VARCHAR(150) DEFAULT 'Software Engineer',
    round_type ENUM('aptitude', 'coding', 'technical', 'hr', 'system_design') NOT NULL,
    difficulty ENUM('easy', 'medium', 'hard') DEFAULT 'medium',
    question_text TEXT NOT NULL,
    ideal_answer TEXT,
    hints_json JSON,
    source_tag VARCHAR(60) DEFAULT 'seeded', -- 'seeded' or 'agent_generated'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_comp_lookup (company_name, round_type, difficulty)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 10. Interview Results
CREATE TABLE interview_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    resume_id INT NULL,
    company_name VARCHAR(150) DEFAULT 'General',
    role_title VARCHAR(150) DEFAULT 'Software Engineer',
    interview_mode ENUM('text', 'voice') NOT NULL DEFAULT 'text',
    language ENUM('en', 'ta', 'bilingual') NOT NULL DEFAULT 'en',
    transcript_json JSON NOT NULL,           -- List of {role, question, answer, feedback, score}
    overall_score DECIMAL(5,2) DEFAULT 0.00,
    communication_score DECIMAL(5,2) DEFAULT 0.00,
    technical_score DECIMAL(5,2) DEFAULT 0.00,
    confidence_score DECIMAL(5,2) DEFAULT 0.00,
    strengths_json JSON,
    improvements_json JSON,
    xp_awarded INT NOT NULL DEFAULT 0,
    conducted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_ires_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_ires_resume FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE SET NULL,
    INDEX idx_ires_user (user_id, conducted_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 11. Daily Tasks
CREATE TABLE daily_tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    task_date DATE NOT NULL,
    title VARCHAR(200) NOT NULL,
    task_type ENUM('resume', 'mcq', 'aptitude', 'interview', 'company', 'roadmap', 'chat') NOT NULL,
    target_count INT NOT NULL DEFAULT 1,
    completed_count INT NOT NULL DEFAULT 0,
    xp_reward INT NOT NULL DEFAULT 25,
    is_completed BOOLEAN NOT NULL DEFAULT FALSE,
    completed_at TIMESTAMP NULL,
    CONSTRAINT fk_dtasks_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_dtasks_user_date (user_id, task_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 12. XP History
CREATE TABLE xp_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    activity_type VARCHAR(80) NOT NULL,      -- e.g., 'resume_upload', 'mcq_complete', 'streak_bonus'
    xp_amount INT NOT NULL,
    reference_id INT NULL,
    description VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_xp_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_xp_user_time (user_id, created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 13. Achievements (Earned Badges per User)
CREATE TABLE achievements (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    badge_code VARCHAR(80) NOT NULL,         -- Matches ./data/badges_catalog.json
    badge_name VARCHAR(120) NOT NULL,
    badge_description VARCHAR(255),
    badge_icon VARCHAR(60) DEFAULT 'award',
    unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_ach_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY uq_user_badge (user_id, badge_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 14. Applications (Job Application Tracker)
CREATE TABLE applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    job_description_id INT NULL,
    company_name VARCHAR(150) NOT NULL,
    role_title VARCHAR(150) NOT NULL,
    status ENUM('saved', 'applied', 'assessment', 'interview', 'offer', 'rejected') NOT NULL DEFAULT 'saved',
    applied_date DATE NULL,
    follow_up_date DATE NULL,
    job_url VARCHAR(500),
    package_lpa DECIMAL(6,2) NULL,
    notes TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_app_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_app_jd FOREIGN KEY (job_description_id) REFERENCES job_descriptions(id) ON DELETE SET NULL,
    INDEX idx_app_user_status (user_id, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 15. Study Progress (Roadmap Weeks/Modules)
CREATE TABLE study_progress (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    roadmap_name VARCHAR(160) NOT NULL,
    week_number INT NOT NULL DEFAULT 1,
    module_title VARCHAR(200) NOT NULL,
    topic_focus VARCHAR(150),
    resources_json JSON,                     -- Offline/local suggested exercises & references
    status ENUM('pending', 'in_progress', 'completed') NOT NULL DEFAULT 'pending',
    progress_percent TINYINT NOT NULL DEFAULT 0,
    target_date DATE NULL,
    completed_at TIMESTAMP NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_sp_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_sp_user_week (user_id, week_number)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

> **Note on keeping 15 core tables + optional enhancements:** Badge catalog definitions live in `data/badges_catalog.json`, and aptitude bank rows live inside `mcq_questions` (`source_type='aptitude'`). Two optional tables you may add later if needed:
> - `chat_messages` (16th table) — to persist Tamil + English chatbot history across devices/logouts (otherwise stored in browser `localStorage`).
> - `assessment_sessions` (17th table) — to survive FastAPI restarts mid-aptitude test or mid-mock interview.

---

## 6. Backend Architecture & FastAPI Endpoints

All endpoints return JSON and use Bearer JWT authentication (`Authorization: Bearer <token>`) except `/health`, `/auth/signup`, and `/auth/login`.

| Group | Method & Path | Purpose |
|---|---|---|
| **Health** | `GET /api/health` | Check API, MySQL, Groq API key/reachability, ChromaDB & Embeddings readiness |
| **Auth** | `POST /api/auth/signup` | Create user + default `student_profiles` + initial daily tasks |
| | `POST /api/auth/login` | Verify bcrypt password, issue JWT, update streak if eligible |
| | `GET /api/auth/me` | Return current user + profile summary |
| **Profile** | `GET /api/profile` | Fetch student profile |
| | `PUT /api/profile` | Update college, branch, CGPA, target role/companies, language |
| **Resume & ATS** | `POST /api/resumes/upload` | Save PDF locally, extract text, extract skills, compute ATS, index ChromaDB |
| | `GET /api/resumes` | List user's uploaded resumes |
| | `GET /api/resumes/{id}` | Full extracted text, skills, ATS breakdown & AI summary |
| | `POST /api/resumes/{id}/rag-query` | Ask questions grounded in the uploaded resume (ChromaDB + Groq API) |
| **Job Matching** | `POST /api/jobs` | Create job description |
| | `GET /api/jobs` | List user + seeded job descriptions |
| | `POST /api/jobs/match` | Hybrid TF-IDF + embedding + skill match + Career Agent advice |
| | `GET /api/jobs/matches` | Past match history |
| **Roadmap** | `POST /api/roadmap/generate` | Run Roadmap Agent using resume + skill gaps + target role |
| | `GET /api/roadmap` | Get user's study modules grouped by week |
| | `PATCH /api/roadmap/{id}` | Update module status/progress (+ XP on completion) |
| **MCQ Engine** | `POST /api/mcq/generate` | Run MCQ Agent to create resume-based MCQs & save to DB |
| | `POST /api/mcq/submit` | Grade answers, store `quiz_results`, award XP + badge checks |
| | `GET /api/mcq/history` | List past quiz results |
| **Aptitude** | `POST /api/aptitude/start` | Start timed adaptive session, serve question #1 (difficulty=2) |
| | `POST /api/aptitude/answer` | Grade answer, adjust difficulty (+1/-1), return next question |
| | `POST /api/aptitude/finish` | Validate timer, persist `quiz_results`, award XP |
| **Company Prep** | `GET /api/company/{name}/questions` | Fetch seeded + saved questions by round/difficulty |
| | `POST /api/company/prepare` | Run Company Agent for tailored prep plan + fresh questions |
| **Mock Interview** | `POST /api/interview/start` | Initialize mock interview (role, company, text/voice, EN/TA) |
| | `POST /api/interview/turn` | Submit candidate answer, get follow-up + live feedback |
| | `POST /api/interview/complete` | Compute rubric scores, persist `interview_results`, award XP |
| **Chat & Mentor** | `POST /api/chat/message` | Bilingual Tamil + English AI chatbot (auto-detects or respects language toggle) |
| | `GET /api/chat/mentor-tip` | Return contextual animated mentor greeting + motivational tip |
| **Voice I/O** | `POST /api/voice/stt` | Upload audio file → `faster-whisper` local transcription (EN/TA) |
| | `POST /api/voice/tts` | Send text → local WAV stream via `pyttsx3` (or `piper-tts`) |
| **Gamification** | `GET /api/gamification/summary` | XP, level, progress to next level, streak, badges |
| | `GET /api/gamification/daily-tasks` | Generate/fetch today's daily missions |
| | `GET /api/gamification/leaderboard` | Top students ordered by XP (ties broken by streak) |
| **Job Tracker** | `GET /api/tracker` | List applications (filter by status) |
| | `POST /api/tracker` | Create application record |
| | `PATCH /api/tracker/{id}` | Move status / update follow-up date / notes |
| | `DELETE /api/tracker/{id}` | Remove application |
| **Analytics** | `GET /api/analytics/overview` | Aggregated scores, trends, weak topics, weekly study velocity |

---

## 7. Multi-Agent Architecture (LangGraph – 6 Agents)

This is the core differentiator of PrepPilot. A single **LangGraph `StateGraph`** routes requests to the right specialist agent while sharing a consistent typed state.

```mermaid
flowchart LR
    In["User Request / FastAPI Route"] --> Sup["Supervisor Router Node"]
    Sup -->|intent=resume| RA["Resume Agent (RAG + Analysis)"]
    Sup -->|intent=mcq| MA["MCQ Agent (JSON Quiz Gen)"]
    Sup -->|intent=roadmap| RMA["Roadmap Agent (Study Plan)"]
    Sup -->|intent=company| CA["Company Agent (Prep Pack)"]
    Sup -->|intent=interview| IA["Interview Agent (Q&A + Rubric)"]
    Sup -->|intent=career| CRA["Career Agent (JD Match + Advice)"]
    RA & MA & RMA & CA & IA & CRA --> Guard["Output Validator / JSON Repair Node"]
    Guard --> Out["Structured Response + DB Save + XP Hook"]
```

### 7.1 Shared LangGraph State (`agents/state.py`)
```python
from typing import Any, Dict, List, Literal, Optional, TypedDict

class PrepPilotState(TypedDict, total=False):
    user_id: int
    intent: Literal["resume", "mcq", "roadmap", "company", "interview", "career", "chat"]
    language: Literal["en", "ta", "bilingual"]
    query: str
    resume_id: Optional[int]
    resume_text: str
    resume_skills: List[str]
    retrieved_chunks: List[str]
    job_description: str
    missing_skills: List[str]
    company_name: str
    role_title: str
    difficulty: str
    interview_history: List[Dict[str, str]]
    response_text: str
    structured_output: Dict[str, Any]
    error: Optional[str]
```

### 7.2 Responsibility Matrix for the 6 AI Agents

| # | Agent | Inputs | Tools / Data | Output Contract |
|---|---|---|---|---|
| 1 | **Resume Agent** | `resume_text`, `query`, `retrieved_chunks` | ChromaDB retriever + `ats_service` + Groq (`llama-3.3-70b-versatile`) | Resume critique, improved bullet points, grounded RAG answers with section citations |
| 2 | **MCQ Agent** | `resume_skills`, `resume_text`, `topic`, `difficulty`, `count` | Groq JSON mode / structured output + repair retry | List of `{question, options: {A,B,C,D}, correct_option, explanation, difficulty}` |
| 3 | **Roadmap Agent** | `resume_skills`, `missing_skills`, `target_role`, `weeks` | Groq + `study_progress` persistence | Week-by-week plan: `{week, module_title, topic_focus, practice_tasks, target_hours}` |
| 4 | **Company Agent** | `company_name`, `role_title`, `resume_skills` | `company_questions` DB + Groq | Exam pattern summary, focus topics, HR/Tech/Coding practice questions + ideal answers |
| 5 | **Interview Agent** | `resume_text`, `company_name`, `interview_history`, `language` | Groq (conversational + rubric grader) | Single adaptive next question during live mode; scored rubric JSON on completion |
| 6 | **Career Agent** | `resume_skills`, `job_description`, `match_score`, `missing_skills` | `matching_service` + Groq | Actionable gap-closure plan, role fit verdict, cover-letter/pitch talking points |

### 7.3 Groq API Factory & Reliability Rules
- **Centralized factory (`agents/llm_factory.py`):**
  ```python
  from langchain_groq import ChatGroq
  from backend.app.core.config import settings

  def get_llm(fast: bool = False, multilingual: bool = False, temperature: float = 0.2):
      if multilingual:
          model = settings.GROQ_MULTILINGUAL_MODEL
      elif fast:
          model = settings.GROQ_FAST_MODEL
      else:
          model = settings.GROQ_PRIMARY_MODEL
      return ChatGroq(
          api_key=settings.GROQ_API_KEY,
          model=model,
          temperature=temperature,
          timeout=settings.GROQ_TIMEOUT_SECONDS,
          max_retries=settings.GROQ_MAX_RETRIES,
      )
  ```
- **Model Routing:** Use `GROQ_FAST_MODEL` (`llama-3.1-8b-instant`) for supervisor intent routing, mentor tips, and quick retries; use `GROQ_PRIMARY_MODEL` (`llama-3.3-70b-versatile`) for deep evaluation, RAG, MCQs, roadmaps, and mock interviews; optionally switch to `GROQ_MULTILINGUAL_MODEL` (`qwen/qwen3-32b`) for Tamil-heavy responses.
- **Structured Output & JSON Validation:** Prefer `llm.with_structured_output(PydanticModel)` (or JSON extraction + **1 automatic repair retry**) so malformed outputs never crash FastAPI.
- **Rate-Limit (`429`) & Network Handling:** Catch Groq rate-limit/timeout errors cleanly — retry with exponential backoff, fall back from `70b` → `8b-instant`, or return a clear `503 Groq API temporarily unavailable / rate-limited` message.
- **Keep Prompts Focused & Secure:** Truncate `resume_text` sensibly to stay well within free-tier TPM (tokens/minute) limits and keep `GROQ_API_KEY` backend-only.
- **Bilingual Control:** Pass explicit language instructions:
  - `en`: Reply in clear professional English.
  - `ta`: Reply in natural, easy-to-understand Tamil (keep technical keywords like `SQL`, `API`, `Python`, `Binary Tree` in English when clearer).
  - `bilingual`: Respond in natural Tanglish/Tamil+English explanations as requested by the user's message.

---

## 8. ML, NLP, RAG & Local Voice Pipelines

### 8.1 ATS-Style Score Calculation (`ats_service.py`) — Deterministic + Explainable (0–100)
| Component | Weight | Local Calculation Method |
|---|---|---|
| **Skill Coverage** | 30 pts | Matched skills vs role/taxonomy core keywords (`skills_taxonomy.json`) |
| **Section Completeness** | 20 pts | Regex detection of Summary, Education, Skills, Projects, Experience, Certifications |
| **Action Verbs & Impact Metrics** | 20 pts | Count of strong verbs (`built`, `optimized`, `deployed`) + numeric impact (`%`, `x`, users, latency) |
| **Formatting & Length Check** | 15 pts | Word count ideal range (300–900 words), clean email/phone/LinkedIn/GitHub presence |
| **Role Keyword Alignment** | 15 pts | Cosine similarity between resume text and target role/JD (if provided, else baseline CS/IT corpus) |

Always return both **total score** and **per-section breakdown + actionable fix list**.

### 8.2 Hybrid Job Description Matching (`matching_service.py`)
Combine three fast local signals:
1. **TF-IDF + Cosine Similarity (35%)** via `scikit-learn` (`TfidfVectorizer(ngram_range=(1,2), stop_words='english')`).
2. **Skill Set Overlap (40%)** using canonicalized skills from `skills_taxonomy.json` + `rapidfuzz` (`token_set_ratio >= 88` for synonym handling like `Postgres` ↔ `PostgreSQL`).
3. **Multilingual Semantic Embedding Similarity (25%)** via local `HuggingFaceEmbeddings` (`BAAI/bge-m3`) cosine similarity (falls back gracefully to 50/50 TF-IDF + Skill overlap if embedding model isn't downloaded yet).

### 8.3 Resume-Based RAG Pipeline (`rag_service.py`)
1. Extract text via `pypdf` (normalize whitespace, strip control characters).
2. Split using `RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=100)`.
3. Embed chunks locally with `HuggingFaceEmbeddings(model_name="BAAI/bge-m3")`.
4. Store in ChromaDB collection named `resume_user_{user_id}` with metadata `{resume_id, chunk_index}`.
5. On query: retrieve top `k=4` chunks → pass strictly into Resume Agent (Groq API) prompt with instruction *"Answer only using the provided resume context; say what is missing if not found."*

### 8.4 Adaptive Aptitude Test Algorithm (`aptitude_engine.py`)
- Question pool stored in `mcq_questions` with `source_type='aptitude'` and `difficulty` in `1..5` (Quant, Logical, Verbal).
- Starts at `difficulty = 2`.
- After each answer:
  - **Correct** → `difficulty = min(5, difficulty + 1)`, streak counter++
  - **Wrong** → `difficulty = max(1, difficulty - 1)`
- Selects an unseen question at the target difficulty (nearest available difficulty fallback).
- **Server-side timer validation:** Records `started_at` and enforces `time_limit_seconds` on finish so client manipulation cannot cheat scores.
- **Weighted score:** Harder questions carry higher weight (`weight = difficulty`).

### 8.5 Voice Pipeline (`voice_service.py`)
- **STT (Input):** Browser records WAV/WebM → FastAPI saves to `./storage/audio/` → converts via `ffmpeg` (if needed) to 16 kHz mono WAV → transcribes via **local `faster-whisper`** (`STT_PROVIDER=local`, supports EN/TA) or **optional Groq `whisper-large-v3-turbo`** (`STT_PROVIDER=groq`, ultra-fast!) → deletes temp file after returning transcript.
- **TTS (Output):** `pyttsx3` renders text to local WAV file (offline Windows SAPI5 voices) → streams `audio/wav` back to React `<audio controls />` → deletes temp file.
  - *Optional Tamil Neural TTS upgrade:* Install `piper-tts` with downloaded local `.onnx` voice models if OS voices lack Tamil pronunciation.

---

## 9. Frontend Architecture (React + Vite + Plain CSS)

> **Styling Rule:** Pure/normal CSS only (`variables.css`, `global.css`, `animations.css`, `pages.css`) — **no Tailwind CSS**. Use CSS Custom Properties, Flexbox/Grid, and `@keyframes` animations for a crisp, fast, offline-friendly UI.

> **Workload Gap Caught:** Your original Frontend table listed **14 UI tasks** but omitted **Profile UI** (Phase 4) and **Job Matching UI** (Phase 8). Both are included below, making **15 React pages** (with Mission + Gamification combined on `GamificationPage.jsx`).

| # | UI Module | React Page | Key Components & Plain-CSS Features |
|---|---|---|---|
| 1 | **Dashboard** | `DashboardPage.jsx` | Hero card, XP/Level bar, Streak card, ATS summary, Daily Missions check, Animated AI Mentor |
| 2 | **Authentication UI** | `AuthPage.jsx` | Login / Signup tabs, validation messages, JWT saved in `localStorage` via `AuthContext` |
| 3 | **Profile UI** *(added – Phase 4)* | `ProfilePage.jsx` | College, degree, CGPA, target role, target companies selector, language (`EN`/`TA`/`Bilingual`) |
| 4 | **Resume UI** | `ResumeLabPage.jsx` | Drag-drop PDF uploader, extracted text preview, Recharts ATS bar chart, skills pills, Resume RAG Q&A |
| 5 | **Job Matching UI** *(added – Phase 8)* | `JobMatcherPage.jsx` | Paste/pick JD, match score gauge, Matched vs Missing skills chips, Career Agent guidance |
| 6 | **Roadmap UI** | `RoadmapPage.jsx` | Generate plan button, Week 1–N accordion cards, status selector, animated progress bar |
| 7 | **MCQ UI** | `McqArenaPage.jsx` | Topic/difficulty/count picker, Resume-based MCQ quiz cards, instant score, explanations & CSS confetti |
| 8 | **Aptitude UI** | `AptitudeTestPage.jsx` | Smooth JS `setInterval` countdown synced to server deadline, adaptive difficulty badge, result chart |
| 9 | **Company UI** | `CompanyPrepPage.jsx` | Company selector (TCS, Infosys, Zoho, Wipro, Amazon, etc.), round tabs, AI fresh Q&A generator |
| 10 | **Interview UI** | `MockInterviewPage.jsx` | Role/company/mode (Text or Voice) & language selector, live chat thread, Recharts radar chart |
| 11 | **Chat UI** | `BilingualChatPage.jsx` | Tamil + English toggle, chat bubbles, native `MediaRecorder` mic input, `<audio>` AI reply |
| 12 | **Mission & Gamification UI** | `GamificationPage.jsx` | Daily missions checklist, streak calendar, Level progress ring, Badge gallery, local Lottie celebrations |
| 13 | **Leaderboard UI** | `LeaderboardPage.jsx` | Top 3 podium cards, ranked table (Level, XP, Streak), highlights logged-in student |
| 14 | **Job Tracker UI** | `JobTrackerPage.jsx` | CSS Grid Kanban/table (`Saved`, `Applied`, `Assessment`, `Interview`, `Offer`, `Rejected`), follow-up alerts |
| 15 | **Analytics UI** | `AnalyticsPage.jsx` | Recharts line, bar, radar & funnel charts: quiz trends, weak topics, weekly XP velocity |

### Animated AI Mentor Widget (`src/components/MentorWidget.jsx`)
- Rendered in the persistent sidebar and Dashboard home card.
- Uses **local** Lottie JSON animations (`/lottie/mentor_idle.json`, `celebrate.json`, `thinking.json`) + plain CSS `@keyframes float`.
- Reacts to student state:
  - Low streak → gentle encouragement
  - High score / badge unlocked → celebratory animation + Tamil/English praise
  - Missing resume → prompts student to upload PDF first

---

## 10. Gamification System Specification

### 10.1 XP Reward Table
| Activity | XP Awarded | Daily Cap / Rule |
|---|---|---|
| Upload & analyze resume | `+50 XP` | Max 2/day |
| First ATS score ≥ 75 | `+40 XP` | One-time bonus |
| Run Job Match analysis | `+20 XP` | Max 5/day |
| Complete Resume MCQ quiz | `+10 XP` per correct answer (`+20` bonus if ≥ 80%) | Always |
| Complete Adaptive Aptitude test | `+30 XP` base + `+5 XP` per weighted correct | Always |
| Complete Roadmap module | `+35 XP` | Per module |
| Complete Company Prep session | `+25 XP` | Max 3/day |
| Complete AI Mock Interview | `+75 XP` (`+25` bonus if score ≥ 75) | Max 3/day |
| Complete a Daily Mission | `+25 to +50 XP` | Once per mission |
| Maintain Daily Streak | `+10 XP × min(streak, 7)` | Once per day |

### 10.2 Level Progression Formula
Simple, transparent formula:
$$\text{level} = \left\lfloor \sqrt{\frac{\text{xp\_total}}{100}} \right\rfloor + 1$$
- Level 1: `0–99 XP` (Placement Rookie)
- Level 2: `100–399 XP` (Skill Builder)
- Level 3: `400–899 XP` (Quiz Challenger)
- Level 4: `900–1,599 XP` (Interview Ready)
- Level 5: `1,600–2,499 XP` (Placement Pro)
- Level 6+: `2,500+ XP` (PrepPilot Champion)

### 10.3 Badges Catalog (`data/badges_catalog.json`)
| Code | Badge Name | Unlock Condition |
|---|---|---|
| `first_resume` | First Launch | Upload first resume PDF |
| `ats_master` | ATS Optimizer | Achieve ATS score ≥ 80 |
| `quiz_starter` | Quiz Starter | Complete 1 MCQ quiz |
| `aptitude_ace` | Aptitude Ace | Score ≥ 80% on adaptive aptitude |
| `streak_3` | Consistency Spark | Reach 3-day streak |
| `streak_7` | Unstoppable Week | Reach 7-day streak |
| `interviewer_pro` | Mock Master | Complete 3 mock interviews |
| `polyglot_chat` | Bilingual Explorer | Use Tamil/Bilingual chat or interview |
| `tracker_pro` | Pipeline Builder | Track 5+ job applications |
| `xp_1000` | Rising Star | Reach 1,000 total XP |

### 10.4 Daily Missions Logic
Auto-generated once per `(user_id, today_date)` with 3 varied tasks:
1. Quick Quiz mission (e.g., *Complete 1 Resume MCQ Quiz*)
2. Core Prep mission (e.g., *Finish 1 Aptitude Test or Company Prep*)
3. Growth mission (e.g., *Update 1 Roadmap module or Practice 1 Mock Interview*)

---

## 11. 25-Phase Execution Plan (Step-by-Step Checklist)

Track progress directly by checking off `[x]` as you complete each phase.

### Phase 1 – Project Planning and Architecture `[Planning]`
- [x] Finalize folder structure, local ports (`8000`, `5173`, `3306`), and `.env.example`.
- [ ] Install MySQL 8.0 (or Docker MySQL) and FFmpeg locally. *(Python 3.13.5 & Node v22.19.0 detected)*
- [ ] Add your `GROQ_API_KEY` to `.env` and confirm active Groq models (`llama-3.3-70b-versatile`, `llama-3.1-8b-instant`).
- [ ] Cache local embedding model (`BAAI/bge-m3` or `paraphrase-multilingual-MiniLM-L12-v2`).
- [ ] Run `scripts/verify_local_health.py` to confirm MySQL, Groq API, ChromaDB, and embeddings respond.
- **Done when:** All services pass health check locally with MySQL + ChromaDB + Groq API ready.

### Phase 2 – UI Design and Dashboard `[Frontend]`
- [x] Set up React (Vite) + plain CSS layout (`App.jsx`, `Layout.jsx`, CSS variables/animations).
- [x] Place local Lottie `.json` animation in `frontend/public/lottie/mentor_idle.json`.
- [x] Build Dashboard (`DashboardPage.jsx`) with KPI cards, XP progress bar, daily missions & quick links.
- **Done when:** App opens at `http://127.0.0.1:5173` with consistent plain-CSS styling.

### Phase 3 – Login and Signup `[Frontend + Backend]`
- [x] Implement `users` model, bcrypt hashing, JWT create/verify (`core/security.py`).
- [x] Build `/api/auth/signup`, `/api/auth/login`, `/api/auth/me`.
- [x] Build `AuthPage.jsx` + `ProtectedRoute.jsx` (`localStorage` JWT persistence).
- **Done when:** New student signs up, logs in, reloads page safely, and invalid creds return `401`.

### Phase 4 – Student Profile Management `[Full Stack]`
- [x] Implement `student_profiles` model and auto-creation on signup.
- [x] Build `GET/PUT /api/profile`.
- [x] Build `ProfilePage.jsx` (college, branch, CGPA, target role/companies, language).
- **Done when:** Profile updates persist in MySQL across restarts.

### Phase 5 – Resume PDF Upload `[Frontend + Backend]`
- [x] Validate `.pdf` extension, `%PDF-` magic bytes, MIME type, and `MAX_RESUME_SIZE_MB` limit.
- [x] Store safely using UUID filename in `./storage/resumes/<user_id>/` (block path traversal).
- [x] Build `POST /api/resumes/upload` and upload widget in `ResumeLabPage.jsx`.
- **Done when:** Valid PDF saves locally & invalid/oversized files are rejected cleanly.

### Phase 6 – Resume Text Extraction `[Backend]`
- [x] Build `pdf_service.py` using `pypdf` with whitespace normalization.
- [x] Build `skill_extractor.py` using `data/skills_taxonomy.json` + regex/synonym matching.
- [x] Persist `extracted_text` in `resumes` and skills in `resume_skills`.
- **Done when:** Uploaded resume shows accurate extracted text and categorized skills.

### Phase 7 – ATS-Style Score Calculation `[AI / Backend]`
- [x] Implement deterministic scoring in `ats_service.py` (Section 8.1 rubric).
- [x] Store `ats_score` and `ats_breakdown_json` in `resumes`.
- [x] Visualize score gauge, breakdown bars, and improvement tips in `ResumeLabPage.jsx`.
- **Done when:** Weak vs strong resumes produce noticeably different, explainable scores.

### Phase 8 – Job Description Matching `[ML / Backend]`
- [x] Seed sample JDs (`data/seed_job_descriptions.json`).
- [x] Build `matching_service.py` (TF-IDF + Skill Overlap + `bge-m3` semantic similarity).
- [x] Build Career Agent advice integration + `job_descriptions` / `job_matches` persistence.
- [x] Build `JobMatcherPage.jsx` showing match %, matched skills, missing skills.
- **Done when:** Matching a resume against 2 different JDs accurately ranks the better fit higher.

### Phase 9 – Resume-Based RAG `[AI]`
- [x] Implement `rag_service.py` (chunking → `bge-m3` embeddings → ChromaDB persist + lexical fallback).
- [x] Build Resume Agent node (`agents/nodes/resume_agent.py`) grounded in retrieved chunks.
- [x] Expose `POST /api/resumes/{id}/rag-query` and Q&A box in `ResumeLabPage.jsx`.
- **Done when:** Asking about projects/skills returns grounded answers and flags unmentioned items.

### Phase 10 – Personalized Learning Roadmap `[AI Agent]`
- [x] Build Roadmap Agent (`agents/nodes/roadmap_agent.py`) producing structured weekly JSON.
- [x] Persist modules to `study_progress` and expose `GET/POST/PATCH /api/roadmap`.
- [x] Build `RoadmapPage.jsx` with interactive status updates and progress bar.
- **Done when:** Generating a roadmap fills week-by-week cards personalized to missing skills.

### Phase 11 – Resume-Based MCQ Generator `[AI]`
- [x] Build MCQ Agent (`agents/nodes/mcq_agent.py`) with validation + JSON repair retry.
- [x] Save generated MCQs to `mcq_questions`; evaluate & store in `quiz_results`.
- [x] Build `McqArenaPage.jsx` with quiz flow, explanations, and instant score.
- **Done when:** MCQs reference the student's actual resume skills and grade accurately.

### Phase 12 – Adaptive Aptitude Test `[ML / Backend]`
- [x] Seed `data/seed_aptitude_bank.json` (20 questions, levels 1–5 across Quant, Logical, Verbal).
- [x] Build `aptitude_engine.py` with adaptive difficulty step-up/down and server timer validation.
- [x] Build `AptitudeTestPage.jsx` with countdown timer, difficulty indicator, and result breakdown.
- **Done when:** Answering right escalates difficulty, answering wrong drops it, and timeout auto-submits.

### Phase 13 – Company Preparation Agent `[AI Agent]`
- [x] Seed `data/seed_company_questions.json` for top recruiters (TCS, Infosys, Zoho, Wipro, Cognizant, Amazon).
- [x] Build Company Agent (`agents/nodes/company_agent.py`) to combine DB bank + fresh AI questions.
- [x] Build `CompanyPrepPage.jsx` with company picker and round tabs.
- **Done when:** Selecting a company returns pattern guide + round-wise practice questions.

### Phase 14 – AI Mock Interview `[AI]`
- [x] Build Interview Agent (`agents/nodes/interview_agent.py`) supporting live turn-by-turn questioning + final rubric evaluation.
- [x] Persist completed transcripts & scores in `interview_results`.
- [x] Build `MockInterviewPage.jsx` with radar chart feedback (Communication, Technical, Confidence).
- **Done when:** Completing a 5-turn mock interview generates scored rubric feedback saved to DB.

### Phase 15 – Voice Input and Output `[AI]`
- [x] Implement `voice_service.py` using local `faster-whisper` (STT) + optional Groq Whisper + `pyttsx3` (TTS).
- [x] Expose `/api/voice/stt` and `/api/voice/tts` with automatic temp file cleanup.
- [x] Wire `AudioRecorder.jsx` (`MediaRecorder`) & `<audio>` playback into `MockInterviewPage.jsx` and `BilingualChatPage.jsx`.
- **Done when:** Speaking a question transcribes locally and AI reply plays back offline.

### Phase 16 – Tamil + English AI Chatbot `[AI]`
- [x] Add bilingual prompt templates (`agents/prompts/common.py`, `agent_prompts.py`) preserving technical terms accurately.
- [x] Expose `/api/chat/message` with `language` (`en` / `ta` / `bilingual`).
- [x] Build `BilingualChatPage.jsx` with language selector and clean Unicode rendering.
- **Done when:** Chatbot answers fluently in English, Tamil, and mixed Tamil+English offline.

### Phase 17 – Animated AI Mentor `[Frontend]`
- [x] Bundle local Lottie animation (`mentor_idle.json`) + CSS `@keyframes` float/pop/confetti.
- [x] Build `MentorWidget.jsx` + `/api/chat/mentor-tip` context engine.
- [x] Display reactive mentor tips on Dashboard, Sidebar, Quizzes, and Achievement events.
- **Done when:** Mentor animates locally with zero internet access and adapts to progress.

### Phase 18 – XP, Levels and Badges `[Full Stack]`
- [x] Build `gamification_service.py` with XP awards, level formula, and `badges_catalog.json` rule checks.
- [x] Wire XP hooks into resume upload, job match, MCQ, aptitude, roadmap, interview, and tracker.
- [x] Render XP bar, level badge, and unlocked/locked badge cards in `GamificationPage.jsx`.
- **Done when:** Completing activities increments `xp_history`, updates level, and unlocks badges accurately.

### Phase 19 – Daily Missions and Streaks `[Full Stack]`
- [x] Auto-generate 3 daily missions per user per date in `daily_tasks`.
- [x] Update `current_streak`, `longest_streak`, and `last_active_date` on first daily action.
- [x] Display missions checklist and streak widget on Dashboard & Missions page.
- **Done when:** Completing tasks marks missions done and awards streak bonus XP once/day.

### Phase 20 – Student Leaderboard `[Full Stack]`
- [x] Build `GET /api/gamification/leaderboard` ranking by `xp_total DESC, current_streak DESC`.
- [x] Seed 5 demo student accounts (`seed_data.py`) so rankings look realistic locally.
- [x] Build `LeaderboardPage.jsx` highlighting the logged-in user and top 3 podium.
- **Done when:** Earning XP immediately updates rank order on the leaderboard.

### Phase 21 – Job Application Tracker `[Full Stack]`
- [x] Implement CRUD routes `/api/tracker` against `applications`.
- [x] Build `JobTrackerPage.jsx` with Kanban pipeline (`Saved` → `Offer`/`Rejected`), follow-up dates, and package.
- **Done when:** Applications can be added, moved across stages, edited, and deleted.

### Phase 22 – Performance Analytics `[Full Stack]`
- [x] Build `analytics_service.py` aggregating SQL stats across quizzes, aptitude, interviews, XP, and roadmap.
- [x] Build `AnalyticsPage.jsx` with Recharts line, bar, radar, and funnel charts.
- **Done when:** Charts update dynamically after completing quizzes, interviews, or applications.

### Phase 23 – Database Integration `[Backend]`
- [x] Implement all 15 MySQL ORM tables, foreign keys, indexes, and `utf8mb4` collation via `scripts/init_db.py`.
- [x] Confirm cascade deletes and zero orphaned records (verified in SQLite runtime smoke test).
- [x] Verify Tamil Unicode round-trip insert/select across `users` and `student_profiles`.
- [ ] Run `scripts/init_db.py` and `scripts/seed_data.py` against your local MySQL 8.0 server.
- **Done when:** Fresh empty DB initializes cleanly and seeds reproducibly in one command.

### Phase 24 – Testing and Debugging `[Testing]`
- [x] Write automated `pytest` unit + integration suites covering all 12 workload test items (Section 13).
- [x] Run offline syntax compilation, JSON validation, and backend service smoke verification.
- [ ] Run full `pytest` inside `.venv` after installing `requirements-backend.txt` and live Groq tests with `GROQ_API_KEY`.
- **Done when:** Core test suite passes and full E2E user journey runs cleanly.

### Phase 25 – Deployment and Documentation `[Finalization]`
- [x] Polish `scripts/run_local.ps1` (one-click local launch for FastAPI + React Vite).
- [x] Write `README.md` with setup steps, `.env` Groq key instructions, and test commands.
- [x] Verify `.env` is gitignored so `GROQ_API_KEY` is never committed.
- [x] Write `tests/e2e_checklist.md` for final demo walkthrough.
- **Done when:** Another machine can clone, set `GROQ_API_KEY` in `.env`, run setup, and launch PrepPilot locally in minutes.

---

## 12. Recommended Milestone Build Order

Build in **vertical slices** so you always have a working local app instead of leaving integration to the end:

| Milestone | Phases Included | Working Demo Outcome |
|---|---|---|
| **M1 – Foundation & Auth** | 1, 2, 3, 4, 23 (schema) | Local MySQL + Groq API verified, login/signup, profile, themed dashboard |
| **M2 – Resume & Career Core** | 5, 6, 7, 8, 9 | PDF upload → ATS score → Job matching → Resume RAG Q&A |
| **M3 – Prep & Assessment Core** | 10, 11, 12, 13 | Roadmap Agent, Resume MCQs, Adaptive Aptitude, Company Prep Agent |
| **M4 – Interview, Voice & Tamil AI** | 14, 15, 16, 17 | Mock Interview Agent, offline STT/TTS, Bilingual chatbot, Animated Mentor |
| **M5 – Gamification & Analytics** | 18, 19, 20, 21, 22 | XP/Levels/Badges, Daily Missions, Streaks, Leaderboard, Tracker, Charts |
| **M6 – QA & Local Release** | 24, 25 | Full pytest suite, offline verification, one-click launcher & README |

---

## 13. Testing & Verification Workload

Covers all **12 required testing items** from the project workload:

| # | Test Area | Automated Test File | Key Assertions |
|---|---|---|---|
| 1 | Login & Signup | `tests/unit/test_auth_security.py` | Valid signup, duplicate email `409`, bcrypt hash != plaintext, invalid password `401`, expired JWT rejected |
| 2 | PDF Upload | `tests/integration/test_api_flow.py` | Accepts valid PDF, rejects `.exe`/`.txt`, enforces size limit, saves under UUID path |
| 3 | Resume Extraction | `tests/unit/test_pdf_and_ats.py` | Non-empty extracted text, detects contact info & skills accurately |
| 4 | ATS Score Validation | `tests/unit/test_pdf_and_ats.py` | Score always in `[0, 100]`, strong resume > weak resume, breakdown sums cleanly |
| 5 | Job Matching | `tests/unit/test_job_matching.py` | Matching JD scores higher than unrelated JD, missing skills accurately listed |
| 6 | MCQ Answer Validation | `tests/integration/test_api_flow.py` | Correct answer tally matches manual ground truth, invalid option rejected, XP awarded |
| 7 | Aptitude Timer | `tests/unit/test_adaptive_aptitude.py` | Difficulty climbs on right answers, drops on wrong, expired timer flagged/auto-closed |
| 8 | AI Agent Responses | `tests/integration/test_agents.py` | All 6 agents return valid schemas (no uncaught JSON parse failures); Tamil output contains Tamil script |
| 9 | Voice Input / Output | `tests/integration/test_voice_local.py` | Local WAV transcribes accurately via `faster-whisper`; TTS returns non-empty WAV bytes; temp files cleaned up |
| 10 | XP & Leaderboard | `tests/unit/test_gamification.py` | Exact XP sum, level boundary transitions, badge idempotency (no duplicate badges), correct leaderboard sort |
| 11 | Database Testing | `tests/integration/test_db_schema.py` | All 15 tables exist, FK cascade works, `utf8mb4` Tamil round-trip preserved |
| 12 | Full Integration Testing | `tests/integration/test_api_flow.py` + manual E2E | Signup → Upload → ATS → Match → RAG → Roadmap → MCQ → Aptitude → Interview → XP → Tracker → Analytics |

### Running Tests Locally
```powershell
# Fast unit + API tests (no Groq calls/audio needed)
pytest tests/unit tests/integration/test_db_schema.py tests/integration/test_api_flow.py -v

# Live AI agent tests (requires valid GROQ_API_KEY in .env)
pytest tests/integration/test_agents.py -m llm -v

# Local voice tests (requires faster-whisper + pyttsx3)
pytest tests/integration/test_voice_local.py -m voice -v
```

---

## 14. Local Run Scripts & Daily Dev Workflow

### `scripts/run_local.ps1` (One-Command Local Startup)
```powershell
# Activate venv and launch FastAPI + React (Vite) locally
.\.venv\Scripts\Activate.ps1

Write-Host "Starting PrepPilot FastAPI Backend on http://127.0.0.1:8000 ..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; .\.venv\Scripts\Activate.ps1; uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload"

Start-Sleep -Seconds 2

Write-Host "Starting PrepPilot React Frontend on http://127.0.0.1:5173 ..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\frontend'; npm run dev -- --host 127.0.0.1 --port 5173"
```

### Startup Checklist Every Dev Session
1. Confirm MySQL service (or `docker compose -f docker-compose.local.yml up -d`) is running.
2. Confirm `GROQ_API_KEY` is set in `.env` (with internet access for Groq API calls).
3. Run `.\scripts\run_local.ps1`.
4. Open:
   - App UI: `http://127.0.0.1:5173`
   - API Swagger Docs: `http://127.0.0.1:8000/docs`

---

## 15. Common Pitfalls, Tamil Unicode & Groq API Tips

| Issue | Root Cause | Fix |
|---|---|---|
| **Tamil text turns into `???` in MySQL** | Default `latin1` or missing `?charset=utf8mb4` | Create DB/tables with `utf8mb4_unicode_ci` **and** keep `?charset=utf8mb4` in `DATABASE_URL` |
| **Tamil text looks blocky in UI/charts** | Missing Unicode font | Use system `Nirmala UI` (built into Windows 10/11) or bundle `Noto Sans Tamil` locally in CSS |
| **Groq `429 Too Many Requests` / TPM limit** | Free-tier token/request burst during MCQ or multi-turn interview | Truncate long resume text, enable `max_retries=2`, and auto-fallback from `llama-3.3-70b-versatile` → `llama-3.1-8b-instant` |
| **Groq `404` / deprecated model error** | Model ID retired or renamed | Check live IDs at `https://api.groq.com/openai/v1/models` and update `GROQ_PRIMARY_MODEL` in `.env` |
| **Trying to call Groq for embeddings** | Groq API does not host text embedding models | Keep embeddings local with `HuggingFaceEmbeddings` (`BAAI/bge-m3` or `paraphrase-multilingual-MiniLM-L12-v2`) |
| **Leaking `GROQ_API_KEY`** | Committed `.env` or exposed via `VITE_GROQ_API_KEY` | Keep `.env` in `.gitignore`, read key only inside FastAPI backend (never prefix with `VITE_`) |
| **Broken JSON from LLM** | Extra prose or markdown fences around JSON | Use `with_structured_output(PydanticModel)` + regex extract `{...}` / `[...]` + 1 repair retry |
| **ChromaDB telemetry or internet warning** | Default telemetry | Set `ANONYMIZED_TELEMETRY=False` in `.env` |
| **CORS blocked in React dev server** | FastAPI missing Vite origin | Allow `http://127.0.0.1:5173` and `http://localhost:5173` in FastAPI CORS (or use Vite `/api` proxy) |
| **Aptitude timer manipulated on client** | JS timer can be paused in DevTools | Store `session_started_at` on the **FastAPI backend** and enforce deadline server-side |
| **Whisper fails on WebM browser audio** | Missing FFmpeg binary | Install FFmpeg on Windows PATH and convert input audio to 16 kHz mono WAV (or switch `STT_PROVIDER=groq`) |

---

## 16. Definition of Done (Final Demo Checklist)

- [ ] **Local Stack Verified:** FastAPI (`8000`), React Vite (`5173`), MySQL (`3306`), ChromaDB, local embeddings, local Lottie animations, and local TTS all work seamlessly on `localhost` with `GROQ_API_KEY` powering all 6 AI agents.
- [ ] **Secrets Safe:** `.env` is gitignored and `GROQ_API_KEY` is never referenced in `frontend/`.
- [ ] **All 15 MySQL Tables** populated cleanly via `scripts/init_db.py` and `scripts/seed_data.py`.
- [ ] **All 6 AI Agents** verified inside LangGraph (`Resume`, `MCQ`, `Roadmap`, `Company`, `Interview`, `Career`) with Pydantic validation + `429` fallback.
- [ ] **Tamil + English Mode** verified in both chatbot and mock interview, stored accurately in MySQL (`utf8mb4`).
- [ ] **All 15 React Pages (Plain CSS, no Tailwind)** accessible, auth-protected, responsive, and error-handled.
- [ ] **Gamification Loop Verified:** Action → XP awarded → Level updated → Mission completed → Streak incremented → Badge unlocked → Leaderboard refreshed.
- [ ] **Automated Test Suite** passes with no failing critical tests.
- [ ] **Clean Demo Script** ready showing end-to-end placement preparation in 5–7 minutes.

---

*Ready to start building? Begin with **Milestone 1 (Phases 1–4 + 23)** and check off each box as you go!*
