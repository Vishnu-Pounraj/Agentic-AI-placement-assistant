"""Centralized Groq LLM & local HuggingFace embedding factory with fallback & JSON repair."""

import json
import logging
import re
from functools import lru_cache
from typing import Any
from fastapi import HTTPException, status

from backend.app.core.config import settings

logger = logging.getLogger("preppilot.llm")


def _ensure_groq_key() -> None:
    if not settings.GROQ_API_KEY or settings.GROQ_API_KEY.startswith("gsk_replace"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="GROQ_API_KEY is not configured. Add your key to .env and restart the backend.",
        )


def get_llm(fast: bool = False, multilingual: bool = False, temperature: float | None = None):
    """Return a configured ChatGroq client for the requested workload tier."""
    _ensure_groq_key()
    from langchain_groq import ChatGroq

    if multilingual:
        model = settings.GROQ_MULTILINGUAL_MODEL
    elif fast:
        model = settings.GROQ_FAST_MODEL
    else:
        model = settings.GROQ_PRIMARY_MODEL

    return ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model=model,
        temperature=settings.GROQ_TEMPERATURE if temperature is None else temperature,
        timeout=settings.GROQ_TIMEOUT_SECONDS,
        max_retries=settings.GROQ_MAX_RETRIES,
    )


def invoke_text_with_fallback(
    system_prompt: str,
    user_prompt: str,
    fast: bool = False,
    multilingual: bool = False,
    temperature: float | None = None,
) -> str:
    """Invoke Groq LLM with automatic fallback from primary/multilingual model to fast 8B model."""
    from langchain_core.messages import HumanMessage, SystemMessage

    messages = [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
    tiers = [{"fast": fast, "multilingual": multilingual}]
    if not fast:
        tiers.append({"fast": True, "multilingual": False})

    last_exc: Exception | None = None
    for idx, tier in enumerate(tiers):
        try:
            llm = get_llm(temperature=temperature, **tier)
            resp = llm.invoke(messages)
            return resp.content if isinstance(resp.content, str) else str(resp.content)
        except HTTPException:
            raise
        except Exception as exc:
            last_exc = exc
            logger.warning("Groq call failed on tier %s (attempt %d): %s", tier, idx + 1, exc)

    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail=f"Groq API temporarily unavailable or rate-limited: {last_exc}",
    )


def _strip_json_fences(raw: str) -> str:
    cleaned = raw.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def extract_json_payload(raw: str) -> Any:
    """Extract first valid JSON object or array from an LLM response string."""
    cleaned = _strip_json_fences(raw)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    match = re.search(r"(\{[\s\S]*\}|\[[\s\S]*\])", cleaned)
    if match:
        return json.loads(match.group(1))
    raise ValueError("No valid JSON object or array found in LLM output.")


def invoke_json_with_repair(
    system_prompt: str,
    user_prompt: str,
    fast: bool = False,
    multilingual: bool = False,
) -> Any:
    """Invoke Groq for JSON output and perform 1 automatic repair attempt if malformed."""
    raw = invoke_text_with_fallback(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        fast=fast,
        multilingual=multilingual,
        temperature=0.1,
    )
    try:
        return extract_json_payload(raw)
    except Exception as first_err:
        logger.warning("JSON parse failed (%s); attempting 1 repair call.", first_err)
        repaired = invoke_text_with_fallback(
            system_prompt="You are a JSON repair utility. Return ONLY valid raw JSON, no markdown or commentary.",
            user_prompt=f"Fix this malformed JSON and preserve all data:\n{raw}",
            fast=True,
            temperature=0.0,
        )
        return extract_json_payload(repaired)


@lru_cache(maxsize=1)
def get_embeddings():
    """Return local multilingual HuggingFace embeddings (Groq has no embeddings API)."""
    from langchain_huggingface import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(
        model_name=settings.LOCAL_EMBED_MODEL,
        model_kwargs={"device": settings.EMBED_DEVICE},
        encode_kwargs={"normalize_embeddings": True},
    )
