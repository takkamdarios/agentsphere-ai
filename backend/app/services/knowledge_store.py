"""Persist and search knowledge documents with embeddings."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.knowledge import KnowledgeChunk, KnowledgeDocument
from app.services.rag import build_chunks_for_document, retrieve, retrieve_semantic_from_chunks


async def ingest_document(
    db: AsyncSession,
    *,
    organization_id: str,
    doc_id: str,
    title: str,
    content: str,
    source_path: str = "",
    created_by: str = "",
    restricted: bool = False,
) -> KnowledgeDocument:
    existing = await db.scalar(
        select(KnowledgeDocument).where(
            KnowledgeDocument.organization_id == organization_id,
            KnowledgeDocument.doc_id == doc_id,
        )
    )
    if existing:
        existing.version += 1
        existing.title = title
        existing.content = content
        existing.source_path = source_path
        existing.restricted = restricted
        document = existing
        old_chunks = await db.execute(
            select(KnowledgeChunk).where(KnowledgeChunk.document_id == existing.id)
        )
        for chunk in old_chunks.scalars().all():
            await db.delete(chunk)
    else:
        document = KnowledgeDocument(
            organization_id=organization_id,
            doc_id=doc_id,
            title=title,
            content=content,
            source_path=source_path,
            created_by=created_by,
            restricted=restricted,
        )
        db.add(document)
        await db.flush()

    for chunk in build_chunks_for_document(doc_id, title, content, source_path):
        db.add(
            KnowledgeChunk(
                organization_id=organization_id,
                document_id=document.id,
                chunk_index=chunk["chunk_index"],
                content=chunk["content"],
                embedding=chunk["embedding"],
                token_count=chunk["token_count"],
            )
        )
    await db.flush()
    return document


async def search_knowledge_hybrid(
    db: AsyncSession,
    *,
    organization_id: str,
    query: str,
    limit: int = 3,
    include_restricted: bool = False,
) -> list[dict]:
    docs = await db.execute(
        select(KnowledgeDocument).where(KnowledgeDocument.organization_id == organization_id)
    )
    documents = {
        d.id: d
        for d in docs.scalars().all()
        if include_restricted or not d.restricted
    }
    if not documents:
        # Fall back to file corpus when DB empty.
        return [c.as_dict() for c in retrieve(query, limit=limit)]

    chunk_rows = await db.execute(
        select(KnowledgeChunk).where(
            KnowledgeChunk.organization_id == organization_id,
            KnowledgeChunk.document_id.in_(list(documents.keys())),
        )
    )
    payload = []
    for chunk in chunk_rows.scalars().all():
        doc = documents.get(chunk.document_id)
        if doc is None:
            continue
        payload.append(
            {
                "doc_id": doc.doc_id,
                "document_id": doc.id,
                "title": doc.title,
                "content": chunk.content,
                "source_path": doc.source_path,
                "chunk_index": chunk.chunk_index,
                "embedding": list(chunk.embedding or []),
            }
        )
    semantic = retrieve_semantic_from_chunks(query, payload, limit=limit)
    if semantic:
        return [c.as_dict() for c in semantic]
    # Complementary lexical search when embeddings yield nothing relevant.
    return [c.as_dict() for c in retrieve(query, limit=limit)]
