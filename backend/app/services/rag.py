"""Hybrid RAG: lexical fallback + optional pgvector semantic retrieval."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from app.services.embeddings import cosine_similarity, embed_text

REPO_ROOT = Path(__file__).resolve().parents[3]
KB_DIR = REPO_ROOT / "knowledge-base" / "synthetic"


@dataclass
class Citation:
    doc_id: str
    title: str
    excerpt: str
    path: str
    score: float
    citation: str | None = None
    method: str = "lexical"

    def as_dict(self) -> dict:
        return {
            "doc_id": self.doc_id,
            "title": self.title,
            "excerpt": self.excerpt,
            "path": self.path,
            "score": self.score,
            "citation": self.citation or f"kb://{self.doc_id}",
            "method": self.method,
        }


def _tokenize(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]{3,}", text.lower()) if t not in {"the", "and", "for"}}


def _chunk_text(text: str, chunk_size: int = 700) -> list[str]:
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        if len(current) + len(paragraph) + 1 <= chunk_size:
            current = f"{current}\n{paragraph}".strip()
        else:
            if current:
                chunks.append(current)
            current = paragraph
    if current:
        chunks.append(current)
    return chunks or ([text[:chunk_size]] if text else [])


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


def retrieve(query: str, limit: int = 3, min_score: float = 0.15) -> list[Citation]:
    """Rank synthetic docs by lexical overlap.

    Returns an empty list when nothing meets the relevance threshold.
    Never attaches unrelated zero-score documents merely to invent citations.
    """
    q = _tokenize(query)
    if not q:
        return []

    scored: list[Citation] = []
    for doc in _load_documents():
        tokens = _tokenize(doc["text"])
        overlap = len(q & tokens)
        if overlap == 0:
            continue
        score = overlap / max(1, len(q))
        if score < min_score:
            continue
        excerpt = doc["text"].strip().splitlines()
        excerpt_text = " ".join(excerpt[1:4])[:280] if len(excerpt) > 1 else doc["text"][:280]
        scored.append(
            Citation(
                doc_id=doc["doc_id"],
                title=doc["title"],
                excerpt=excerpt_text,
                path=doc["path"],
                score=round(score, 3),
                method="lexical",
            )
        )
    scored.sort(key=lambda c: c.score, reverse=True)
    return scored[:limit]


def retrieve_semantic_from_chunks(
    query: str,
    chunks: list[dict],
    *,
    limit: int = 3,
    min_score: float = 0.25,
) -> list[Citation]:
    """Semantic ranking over precomputed chunk embeddings."""
    if not query.strip() or not chunks:
        return []
    query_vec = embed_text(query)
    scored: list[Citation] = []
    for chunk in chunks:
        embedding = chunk.get("embedding") or []
        score = cosine_similarity(query_vec, embedding)
        if score < min_score:
            continue
        scored.append(
            Citation(
                doc_id=str(chunk.get("doc_id") or chunk.get("document_id")),
                title=str(chunk.get("title") or "Knowledge chunk"),
                excerpt=str(chunk.get("content") or "")[:280],
                path=str(chunk.get("source_path") or "db://knowledge_chunks"),
                score=round(float(score), 3),
                citation=f"kb://{chunk.get('doc_id')}#chunk-{chunk.get('chunk_index', 0)}",
                method="embedding",
            )
        )
    scored.sort(key=lambda c: c.score, reverse=True)
    return scored[:limit]


def build_chunks_for_document(doc_id: str, title: str, content: str, path: str = "") -> list[dict]:
    chunks = []
    for index, text in enumerate(_chunk_text(content)):
        chunks.append(
            {
                "doc_id": doc_id,
                "title": title,
                "content": text,
                "source_path": path,
                "chunk_index": index,
                "embedding": embed_text(f"{title}\n{text}"),
                "token_count": len(_tokenize(text)),
            }
        )
    return chunks
