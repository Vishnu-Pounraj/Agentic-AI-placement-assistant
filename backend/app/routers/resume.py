"""Resume upload, PDF extraction, skill tagging, ATS scoring, and Resume RAG endpoints."""

from decimal import Decimal
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.agents.graph import run_agent_graph
from backend.app.core.database import get_db
from backend.app.core.security import get_current_user
from backend.app.models.resume import Resume, ResumeSkill
from backend.app.models.user import User
from backend.app.services.ats_service import calculate_ats_score
from backend.app.services.gamification_service import award_xp
from backend.app.services.pdf_service import extract_text_from_pdf, validate_and_save_pdf
from backend.app.services.rag_service import index_resume_chunks, retrieve_resume_chunks
from backend.app.services.skill_extractor import extract_skills

router = APIRouter(prefix="/api/resumes", tags=["Resumes & RAG"])


class RagQueryRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=1000)
    language: str = Field(default="en", pattern="^(en|ta|bilingual)$")


def _serialize_resume(resume: Resume, include_text: bool = False) -> dict:
    data = {
        "id": resume.id,
        "original_filename": resume.original_filename,
        "ats_score": float(resume.ats_score or 0),
        "ats_breakdown": resume.ats_breakdown_json or {},
        "ai_summary": resume.ai_summary,
        "is_indexed_rag": resume.is_indexed_rag,
        "is_active": resume.is_active,
        "uploaded_at": resume.uploaded_at.isoformat() if resume.uploaded_at else None,
        "skills": [
            {
                "id": s.id,
                "skill_name": s.skill_name,
                "category": s.category,
                "proficiency_hint": s.proficiency_hint,
                "frequency": s.frequency,
            }
            for s in resume.skills
        ],
    }
    if include_text:
        data["extracted_text"] = resume.extracted_text or ""
    return data


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    content = await file.read()
    safe_name, saved_path = validate_and_save_pdf(current_user.id, file.filename or "resume.pdf", content)
    extracted_text = extract_text_from_pdf(saved_path)
    skills = extract_skills(extracted_text)
    target_role = current_user.profile.target_role if current_user.profile else None
    ats_score, breakdown = calculate_ats_score(extracted_text, skills, target_role=target_role)

    # Mark previous resumes inactive
    db.query(Resume).filter(Resume.user_id == current_user.id).update({"is_active": False})

    resume = Resume(
        user_id=current_user.id,
        original_filename=safe_name,
        stored_path=str(saved_path),
        extracted_text=extracted_text,
        ats_score=Decimal(str(ats_score)),
        ats_breakdown_json=breakdown,
        is_active=True,
    )
    db.add(resume)
    db.flush()

    for s in skills:
        db.add(
            ResumeSkill(
                resume_id=resume.id,
                skill_name=s["skill_name"],
                category=s["category"],
                proficiency_hint=s["proficiency_hint"],
                frequency=s["frequency"],
            )
        )

    indexed_ok, coll_name = index_resume_chunks(current_user.id, resume.id, extracted_text)
    resume.is_indexed_rag = indexed_ok
    resume.chroma_collection = coll_name

    xp_result = award_xp(
        db,
        current_user.id,
        activity_type="resume_upload",
        xp_amount=50,
        description=f"Uploaded and analyzed resume: {safe_name}",
        reference_id=resume.id,
        task_type="resume",
    )
    db.commit()
    db.refresh(resume)

    return {"resume": _serialize_resume(resume, include_text=True), "gamification": xp_result}


@router.get("")
def list_resumes(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.uploaded_at.desc())
        .all()
    )
    return {"resumes": [_serialize_resume(r) for r in rows]}


@router.get("/{resume_id}")
def get_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")
    return _serialize_resume(resume, include_text=True)


@router.post("/{resume_id}/rag-query")
def rag_query_resume(
    resume_id: int,
    payload: RagQueryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")

    chunks = retrieve_resume_chunks(
        user_id=current_user.id,
        resume_id=resume.id,
        query=payload.query,
        fallback_text=resume.extracted_text or "",
        k=4,
    )
    result = run_agent_graph(
        {
            "user_id": current_user.id,
            "intent": "resume",
            "language": payload.language,
            "query": payload.query,
            "resume_id": resume.id,
            "resume_text": resume.extracted_text or "",
            "resume_skills": [s.skill_name for s in resume.skills],
            "retrieved_chunks": chunks,
        }
    )
    return {
        "answer": result.get("response_text", ""),
        "chunks_used": len(chunks),
        "retrieved_snippets": [c[:260] for c in chunks],
    }
