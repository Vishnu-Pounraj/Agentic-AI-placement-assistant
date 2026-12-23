"""Tamil + English AI Chatbot and contextual Animated AI Mentor tips."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.agents.graph import run_agent_graph
from backend.app.core.database import get_db
from backend.app.core.security import get_current_user
from backend.app.models.resume import Resume
from backend.app.models.user import User
from backend.app.services.gamification_service import award_xp

router = APIRouter(prefix="/api/chat", tags=["Bilingual Chat & Mentor"])


class ChatMessageRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    language: str = Field(default="bilingual", pattern="^(en|ta|bilingual)$")


@router.post("/message")
def chat_message(
    payload: ChatMessageRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    res = run_agent_graph(
        {
            "user_id": current_user.id,
            "intent": "chat",
            "language": payload.language,
            "query": payload.message,
        }
    )
    if payload.language in ("ta", "bilingual"):
        award_xp(
            db,
            current_user.id,
            activity_type="tamil_chat",
            xp_amount=0,
            description="Practiced with Tamil/Bilingual AI mentor",
            task_type="chat",
        )
        db.commit()
    return {"reply": res.get("response_text", ""), "language": payload.language}


@router.get("/mentor-tip")
def mentor_tip(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = current_user.profile
    lang = profile.preferred_language if profile else "bilingual"
    streak = profile.current_streak if profile else 0
    has_resume = db.query(Resume).filter(Resume.user_id == current_user.id).count() > 0

    if not has_resume:
        mood = "idle"
        tip = (
            "Upload your resume PDF in Resume Lab first to unlock ATS score, RAG Q&A, and tailored MCQs!"
            if lang == "en"
            else "வணக்கம்! முதலில் Resume Lab-ல் உங்கள் PDF resume-ஐ upload செய்யுங்கள். ATS score & RAG உடனே கிடைக்கும்!"
        )
    elif streak >= 3:
        mood = "celebrate"
        tip = (
            f"Amazing {streak}-day streak! Try one mock interview today to boost your placement readiness."
            if lang == "en"
            else f"சூப்பர்! {streak}-நாள் streak! இன்று ஒரு AI Mock Interview முயற்சி செய்யுங்கள்!"
        )
    else:
        mood = "idle"
        tip = (
            "Consistency beats cramming! Complete 1 daily mission today for bonus XP."
            if lang == "en"
            else "தினமும் கொஞ்சம் practice செய்தாலே வெற்றி உறுதி! இன்று ஒரு daily mission முடித்து bonus XP பெறுங்கள்."
        )

    return {"mood": mood, "language": lang, "tip": tip}
