"""Local Resume RAG pipeline backed by ChromaDB PersistentClient + local HF embeddings."""

import logging
import re

from backend.app.core.config import settings

logger = logging.getLogger("preppilot.rag")


def chunk_text(text: str, chunk_size: int = 600, overlap: int = 100) -> list[str]:
    clean = re.sub(r"\s+", " ", text or "").strip()
    if not clean:
        return []
    if len(clean) <= chunk_size:
        return [clean]
    chunks: list[str] = []
    start = 0
    while start < len(clean):
        end = start + chunk_size
        chunks.append(clean[start:end].strip())
        if end >= len(clean):
            break
        start = max(start + 1, end - overlap)
    return chunks


def _collection_name(user_id: int) -> str:
    return f"resume_user_{user_id}"


def index_resume_chunks(user_id: int, resume_id: int, text: str) -> tuple[bool, str]:
    """Index resume text into persistent local ChromaDB. Returns (indexed_ok, collection_name)."""
    coll_name = _collection_name(user_id)
    chunks = chunk_text(text)
    if not chunks:
        return False, coll_name

    try:
        import chromadb
        from backend.app.agents.llm_factory import get_embeddings

        settings.resolved_chroma_dir.mkdir(parents=True, exist_ok=True)
        client = chromadb.PersistentClient(path=str(settings.resolved_chroma_dir))
        collection = client.get_or_create_collection(name=coll_name)

        # Remove older chunks for this resume_id
        try:
            collection.delete(where={"resume_id": resume_id})
        except Exception:
            pass

        embeddings = get_embeddings().embed_documents(chunks)
        ids = [f"r{resume_id}_c{i}" for i in range(len(chunks))]
        metadatas = [{"resume_id": resume_id, "chunk_index": i} for i in range(len(chunks))]
        collection.add(ids=ids, documents=chunks, embeddings=embeddings, metadatas=metadatas)
        return True, coll_name
    except Exception as exc:
        logger.warning("ChromaDB RAG indexing skipped/failed for resume %s: %s", resume_id, exc)
        return False, coll_name


def retrieve_resume_chunks(
    user_id: int,
    resume_id: int,
    query: str,
    fallback_text: str = "",
    k: int = 4,
) -> list[str]:
    """Retrieve top-k chunks from ChromaDB; gracefully falls back to lexical chunk scoring."""
    coll_name = _collection_name(user_id)
    try:
        import chromadb
        from backend.app.agents.llm_factory import get_embeddings

        if settings.resolved_chroma_dir.exists():
            client = chromadb.PersistentClient(path=str(settings.resolved_chroma_dir))
            collection = client.get_collection(name=coll_name)
            q_emb = get_embeddings().embed_query(query)
            res = collection.query(
                query_embeddings=[q_emb],
                n_results=k,
                where={"resume_id": resume_id},
            )
            docs = (res.get("documents") or [[]])[0]
            if docs:
                return docs
    except Exception as exc:
        logger.info("Falling back to lexical retrieval for resume %s: %s", resume_id, exc)

    # Lightweight offline fallback using token overlap
    chunks = chunk_text(fallback_text)
    q_tokens = set(re.findall(r"\w+", query.lower()))
    scored = []
    for c in chunks:
        c_tokens = set(re.findall(r"\w+", c.lower()))
        overlap = len(q_tokens & c_tokens)
        scored.append((overlap, c))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:k]]
