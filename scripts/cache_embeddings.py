"""Pre-download local HuggingFace embedding model for fast offline RAG & job matching."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.core.config import settings


def main() -> None:
    from sentence_transformers import SentenceTransformer

    model_name = settings.LOCAL_EMBED_MODEL
    print(f"Downloading/caching local embedding model: {model_name} ...")
    model = SentenceTransformer(model_name, device=settings.EMBED_DEVICE)
    dim = model.get_sentence_embedding_dimension()
    print(f"[OK] Cached `{model_name}` (embedding dim: {dim})")


if __name__ == "__main__":
    main()
