"""Local deterministic embeddings for pgvector (no paid API dependency)."""

from __future__ import annotations

import hashlib
import math
import re


def embed_text(text: str, dims: int = 384) -> list[float]:
    """Produce a stable unit vector from token hashes.

    Labeled as local/deterministic embedding — not a commercial embedding model.
    Suitable for development, CI, and offline portfolio demos with pgvector.
    """
    tokens = re.findall(r"[a-z0-9]{3,}", text.lower())
    if not tokens:
        return [0.0] * dims
    vec = [0.0] * dims
    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:4], "big") % dims
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        weight = 1.0 + (digest[5] / 255.0)
        vec[idx] += sign * weight
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    return sum(x * y for x, y in zip(a, b, strict=True))
