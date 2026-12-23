"""Voice STT (local faster-whisper / optional Groq Whisper) and offline TTS (pyttsx3)."""

import logging
import shutil
import subprocess
import uuid
from functools import lru_cache
from pathlib import Path
from fastapi import HTTPException, status

from backend.app.core.config import settings

logger = logging.getLogger("preppilot.voice")


def _convert_to_wav_16k(input_path: Path, output_path: Path) -> Path:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return input_path
    try:
        subprocess.run(
            [ffmpeg, "-y", "-i", str(input_path), "-ar", "16000", "-ac", "1", str(output_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
            timeout=30,
        )
        return output_path
    except Exception as exc:
        logger.warning("FFmpeg conversion failed, using original file: %s", exc)
        return input_path


@lru_cache(maxsize=1)
def _load_whisper_model():
    from faster_whisper import WhisperModel

    return WhisperModel(
        settings.WHISPER_MODEL_SIZE,
        device=settings.WHISPER_DEVICE,
        compute_type=settings.WHISPER_COMPUTE_TYPE,
    )


def transcribe_audio_bytes(content: bytes, filename: str = "audio.webm", language: str | None = None) -> dict:
    """Transcribe uploaded audio bytes and always clean up temporary files."""
    if not content:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Audio file is empty.")

    settings.resolved_audio_dir.mkdir(parents=True, exist_ok=True)
    suffix = Path(filename or "audio.webm").suffix or ".webm"
    raw_path = settings.resolved_audio_dir / f"{uuid.uuid4().hex}{suffix}"
    wav_path = settings.resolved_audio_dir / f"{uuid.uuid4().hex}.wav"
    raw_path.write_bytes(content)

    lang_arg = None if (not language or language in ("auto", "bilingual")) else language

    try:
        target = _convert_to_wav_16k(raw_path, wav_path) if suffix.lower() != ".wav" else raw_path

        if settings.STT_PROVIDER.lower() == "groq":
            return _transcribe_with_groq(target, lang_arg)

        model = _load_whisper_model()
        segments, info = model.transcribe(str(target), language=lang_arg, beam_size=1)
        text = " ".join(seg.text.strip() for seg in segments).strip()
        return {"text": text, "language": getattr(info, "language", lang_arg or "unknown"), "provider": "faster-whisper"}
    except ImportError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="faster-whisper is not installed yet. Run `pip install -r requirements-ai.txt` or set STT_PROVIDER=groq.",
        ) from exc
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Voice transcription failed: {exc}",
        ) from exc
    finally:
        for p in (raw_path, wav_path):
            try:
                if p.exists():
                    p.unlink()
            except OSError:
                pass


def _transcribe_with_groq(audio_path: Path, language: str | None) -> dict:
    import httpx

    if not settings.GROQ_API_KEY or settings.GROQ_API_KEY.startswith("gsk_replace"):
        raise HTTPException(status_code=503, detail="GROQ_API_KEY is not configured for Groq STT.")
    data = {"model": settings.GROQ_WHISPER_MODEL}
    if language:
        data["language"] = language
    with audio_path.open("rb") as fh:
        resp = httpx.post(
            "https://api.groq.com/openai/v1/audio/transcriptions",
            headers={"Authorization": f"Bearer {settings.GROQ_API_KEY}"},
            data=data,
            files={"file": (audio_path.name, fh, "audio/wav")},
            timeout=30.0,
        )
    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail=f"Groq Whisper error: {resp.text[:200]}")
    return {"text": resp.json().get("text", "").strip(), "language": language or "auto", "provider": "groq-whisper"}


def synthesize_speech_wav(text: str) -> bytes:
    """Render text offline using pyttsx3 to WAV bytes and delete the temp file."""
    clean = (text or "").strip()
    if not clean:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Text for TTS is empty.")

    settings.resolved_audio_dir.mkdir(parents=True, exist_ok=True)
    out_path = settings.resolved_audio_dir / f"tts_{uuid.uuid4().hex}.wav"
    try:
        import pyttsx3

        engine = pyttsx3.init()
        engine.setProperty("rate", settings.TTS_RATE)
        engine.save_to_file(clean[:1500], str(out_path))
        engine.runAndWait()
        if not out_path.exists():
            raise RuntimeError("TTS engine produced no output file.")
        return out_path.read_bytes()
    except ImportError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="pyttsx3 is not installed yet. Run `pip install -r requirements-ai.txt`.",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Offline TTS synthesis failed: {exc}",
        ) from exc
    finally:
        try:
            if out_path.exists():
                out_path.unlink()
        except OSError:
            pass
