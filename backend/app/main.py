from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import settings
from backend.app.core.exceptions import register_exception_handlers
from backend.app.core.logging_config import setup_logging
from backend.app.routers import (
    analytics,
    aptitude,
    auth,
    chat,
    company,
    gamification,
    health,
    interview,
    jobs,
    mcq,
    profile,
    resume,
    roadmap,
    tracker,
    voice,
)

logger = setup_logging()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    for folder in (
        settings.resolved_resume_dir,
        settings.resolved_audio_dir,
        settings.resolved_chroma_dir,
        settings.logs_dir,
    ):
        folder.mkdir(parents=True, exist_ok=True)
    logger.info(
        "PrepPilot backend started (env=%s, groq_primary=%s)",
        settings.APP_ENV,
        settings.GROQ_PRIMARY_MODEL,
    )
    yield
    logger.info("PrepPilot backend shutting down")


app = FastAPI(
    title="PrepPilot API",
    description="AI-Powered Placement Preparation Assistant (Local-First Stack + Groq LLM API)",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

for mod in (
    health,
    auth,
    profile,
    resume,
    jobs,
    roadmap,
    mcq,
    aptitude,
    company,
    interview,
    chat,
    voice,
    gamification,
    tracker,
    analytics,
):
    app.include_router(mod.router)


@app.get("/")
def root():
    return {
        "app": "PrepPilot API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health",
    }
