from backend.app.services.rag_service import chunk_text, retrieve_resume_chunks


def test_chunking_and_lexical_fallback():
    text = (
        "Built a real-time FastAPI microservice with MySQL and Redis. "
        "Designed React dashboard with Recharts analytics. "
        "Trained Scikit-learn classification model with 92 percent accuracy."
    )
    chunks = chunk_text(text, chunk_size=80, overlap=20)
    assert len(chunks) >= 2
    hits = retrieve_resume_chunks(
        user_id=99999,
        resume_id=99999,
        query="FastAPI MySQL microservice",
        fallback_text=text,
        k=2,
    )
    assert hits and "FastAPI" in hits[0]
