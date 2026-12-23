import pytest
from fastapi import HTTPException

from backend.app.services.voice_service import synthesize_speech_wav, transcribe_audio_bytes


def test_empty_audio_and_tts_rejected():
    with pytest.raises(HTTPException) as exc1:
        transcribe_audio_bytes(b"")
    assert exc1.value.status_code == 400

    with pytest.raises(HTTPException) as exc2:
        synthesize_speech_wav("   ")
    assert exc2.value.status_code == 400


@pytest.mark.voice
def test_offline_tts_generates_wav():
    wav = synthesize_speech_wav("Welcome to PrepPilot placement assistant.")
    assert wav[:4] == b"RIFF"
    assert len(wav) > 100
