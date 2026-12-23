"""Check local readiness: MySQL, Groq API key/models, ChromaDB dir, and local folders."""

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import httpx
from sqlalchemy import text
from backend.app.core.config import settings
from backend.app.core.database import engine


def check_folders() -> None:
    for folder in (
        settings.resolved_resume_dir,
        settings.resolved_audio_dir,
        settings.resolved_chroma_dir,
        settings.logs_dir,
    ):
        folder.mkdir(parents=True, exist_ok=True)
    print("[OK] Local storage folders verified")


def check_ffmpeg() -> None:
    path = shutil.which("ffmpeg")
    if path:
        print(f"[OK] FFmpeg found at: {path}")
    else:
        print("[WARN] FFmpeg not found on PATH (needed for browser WebM -> WAV voice conversion)")


def check_mysql() -> None:
    try:
        with engine.connect() as conn:
            val = conn.execute(text("SELECT 1")).scalar()
        print(f"[OK] Database reachable (SELECT 1 -> {val})")
    except Exception as exc:
        print(f"[FAIL] Database not reachable: {exc}")


def check_groq() -> None:
    if not settings.GROQ_API_KEY or settings.GROQ_API_KEY.startswith("gsk_replace"):
        print("[WARN] GROQ_API_KEY is not set in .env yet")
        return
    try:
        resp = httpx.get(
            "https://api.groq.com/openai/v1/models",
            headers={"Authorization": f"Bearer {settings.GROQ_API_KEY}"},
            timeout=10.0,
        )
        if resp.status_code == 200:
            ids = [m["id"] for m in resp.json().get("data", [])]
            has_primary = settings.GROQ_PRIMARY_MODEL in ids
            status_tag = "OK" if has_primary else "WARN"
            print(
                f"[{status_tag}] Groq API reachable ({len(ids)} models). "
                f"Primary `{settings.GROQ_PRIMARY_MODEL}` available: {has_primary}"
            )
        else:
            print(f"[FAIL] Groq API returned HTTP {resp.status_code}: {resp.text[:200]}")
    except Exception as exc:
        print(f"[FAIL] Could not reach Groq API: {exc}")


if __name__ == "__main__":
    print("=== PrepPilot Health Check ===")
    check_folders()
    check_ffmpeg()
    check_mysql()
    check_groq()
