"""Safe PDF upload validation and text extraction via PyPDF."""

import re
import uuid
from pathlib import Path
from fastapi import HTTPException, status
from pypdf import PdfReader

from backend.app.core.config import settings


def validate_and_save_pdf(user_id: int, original_filename: str, content: bytes) -> tuple[str, Path]:
    """Validate PDF extension, magic bytes, and size limit; save under UUID filename."""
    safe_name = Path(original_filename or "resume.pdf").name
    if not safe_name.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files (.pdf) are allowed.",
        )

    max_bytes = settings.MAX_RESUME_SIZE_MB * 1024 * 1024
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded PDF file is empty.",
        )
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds {settings.MAX_RESUME_SIZE_MB} MB limit.",
        )

    # Verify PDF magic bytes (%PDF-)
    if not content[:5] == b"%PDF-":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid PDF content signature (file does not start with %PDF-).",
        )

    user_dir = (settings.resolved_resume_dir / str(user_id)).resolve()
    base_dir = settings.resolved_resume_dir.resolve()
    if base_dir not in user_dir.parents and user_dir != base_dir:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid upload path.")

    user_dir.mkdir(parents=True, exist_ok=True)
    stored_path = user_dir / f"{uuid.uuid4().hex}.pdf"
    stored_path.write_bytes(content)
    return safe_name, stored_path


def extract_text_from_pdf(pdf_path: Path) -> str:
    """Extract and normalize text from a saved PDF file."""
    try:
        reader = PdfReader(str(pdf_path))
        pages = [page.extract_text() or "" for page in reader.pages]
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Could not extract text from PDF: {exc}",
        ) from exc

    raw = "\n".join(pages)
    # Remove null bytes & excessive whitespace while preserving line breaks
    cleaned = re.sub(r"\x00", "", raw)
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()
