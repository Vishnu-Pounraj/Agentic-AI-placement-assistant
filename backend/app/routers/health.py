from fastapi import APIRouter
from sqlalchemy import text

from backend.app.core.config import settings
from backend.app.core.database import engine

router = APIRouter(prefix="/api", tags=["Health"])


@router.get("/health")
def health_check():
    db_ok = False
    db_error = None
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_ok = True
    except Exception as exc:
        db_error = str(exc)

    groq_configured = bool(
        settings.GROQ_API_KEY and not settings.GROQ_API_KEY.startswith("gsk_replace")
    )

    return {
        "status": "ok" if db_ok else "degraded",
        "app_env": settings.APP_ENV,
        "database": {"connected": db_ok, "error": db_error},
        "groq": {
            "configured": groq_configured,
            "primary_model": settings.GROQ_PRIMARY_MODEL,
            "fast_model": settings.GROQ_FAST_MODEL,
        },
        "embeddings": {"model": settings.LOCAL_EMBED_MODEL, "device": settings.EMBED_DEVICE},
        "chroma_dir_exists": settings.resolved_chroma_dir.exists(),
    }
