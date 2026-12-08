"""Lightweight RAG over synthetic knowledge-base markdown (no external vector DB required)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
KB_DIR = REPO_ROOT / "knowledge-base" / "synthetic"


@dataclass
class Citation:
    doc_id: str
    title: str
    excerpt: str
    path: str
    score: float

    def as_dict(self) -> dict:
        return {
            "doc_id": self.doc_id,
            "title": self.title,
            "excerpt": self.excerpt,
            "path": self.path,
            "score": self.score,
            "citation": f"kb://{self.doc_id}",
        }


def _tokenize(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]{3,}", text.lower()) if t not in {"the", "and", "for"}}


def _load_documents() -> list[dict[str, str]]:
    docs: list[dict[str, str]] = []
    if not KB_DIR.exists():
        return docs
    for path in sorted(KB_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title = path.stem.replace("-", " ").title()
        for line in text.splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
                break
        docs.append(
            {
                "doc_id": path.stem,
                "title": title,
                "text": text,
                "path": str(path.relative_to(REPO_ROOT)).replace("\\", "/"),
            }
        )
    return docs


def retrieve(query: str, limit: int = 3) -> list[Citation]:
    """Rank synthetic docs by lexical overlap; returns traceable citations."""
    q = _tokenize(query)
    scored: list[Citation] = []
    for doc in _load_documents():
        tokens = _tokenize(doc["text"])
        overlap = len(q & tokens)
        if overlap == 0 and q:
            continue
        score = overlap / max(1, len(q))
        excerpt = doc["text"].strip().splitlines()
        excerpt_text = " ".join(excerpt[1:4])[:280] if len(excerpt) > 1 else doc["text"][:280]
        scored.append(
            Citation(
                doc_id=doc["doc_id"],
                title=doc["title"],
                excerpt=excerpt_text,
                path=doc["path"],
                score=round(score, 3),
            )
        )
    scored.sort(key=lambda c: c.score, reverse=True)
    if not scored:
        # Always return at least one labeled synthetic source when corpus exists.
        for doc in _load_documents()[:limit]:
            scored.append(
                Citation(
                    doc_id=doc["doc_id"],
                    title=doc["title"],
                    excerpt=doc["text"][:280],
                    path=doc["path"],
                    score=0.0,
                )
            )
    return scored[:limit]
