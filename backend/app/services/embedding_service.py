from __future__ import annotations

import threading
import logging
from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2
from app.config import EMBEDDING_MODEL, EMBEDDING_DIM

logger = logging.getLogger(__name__)

# Module-level singleton — thread-safe double-checked locking
_model: ONNXMiniLM_L6_V2 | None = None
_lock = threading.Lock()


def _get_model() -> ONNXMiniLM_L6_V2:
    """Load the lightweight ONNX MiniLM-L6-v2 model once and cache it."""
    global _model
    if _model is None:
        with _lock:
            if _model is None:
                logger.info(f"Loading embedding model: {EMBEDDING_MODEL}")
                _model = ONNXMiniLM_L6_V2()
                logger.info(f"Embedding model loaded (dim={EMBEDDING_DIM})")
    return _model


def generate_embedding(text: str) -> list[float]:
    """
    Generate a 384-dimensional embedding for the given text.
    Uses ChromaDB's built-in ONNX Runtime MiniLM-L6-v2 — no PyTorch,
    no API key, and low memory footprint (<512 MB compatible).
    """
    model = _get_model()
    vec = model([text])[0]
    return vec.tolist() if hasattr(vec, "tolist") else [float(x) for x in vec]