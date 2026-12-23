"""Voice Input (STT) and Output (TTS) endpoints."""

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, Field

from backend.app.core.security import get_current_user
from backend.app.models.user import User
from backend.app.services.voice_service import synthesize_speech_wav, transcribe_audio_bytes

router = APIRouter(prefix="/api/voice", tags=["Voice I/O"])


class TtsRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1500)


@router.post("/stt")
async def speech_to_text(
    audio: UploadFile = File(...),
    language: str = Form(default="auto"),
    _current_user: User = Depends(get_current_user),
):
    content = await audio.read()
    return transcribe_audio_bytes(content, filename=audio.filename or "audio.webm", language=language)


@router.post("/tts")
def text_to_speech(
    payload: TtsRequest,
    _current_user: User = Depends(get_current_user),
):
    wav_bytes = synthesize_speech_wav(payload.text)
    return Response(content=wav_bytes, media_type="audio/wav")
