"""Knowledge retrieval and document management API."""

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_role
from app.core.security import Role
from app.db.session import get_db
from app.models.knowledge import KnowledgeDocument
from app.models.user import User
from app.services.knowledge_store import ingest_document, search_knowledge_hybrid
from app.services.rag import retrieve

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


class CitationOut(BaseModel):
    doc_id: str
    title: str
    excerpt: str
    path: str
    score: float
    citation: str
    method: str = "lexical"


class DocumentIn(BaseModel):
    doc_id: str = Field(min_length=2, max_length=120)
    title: str = Field(min_length=2, max_length=240)
    content: str = Field(min_length=1, max_length=200000)
    source_path: str = ""
    restricted: bool = False


class DocumentOut(BaseModel):
    id: str
    doc_id: str
    title: str
    version: int
    restricted: bool
    source_path: str

    model_config = {"from_attributes": True}


@router.get("/search", response_model=list[CitationOut])
async def search_knowledge(
    q: str = Query(min_length=1, max_length=500),
    limit: int = Query(default=3, ge=1, le=10),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[CitationOut]:
    hits = await search_knowledge_hybrid(
        db,
        organization_id=user.organization_id,
        query=q,
        limit=limit,
        include_restricted=user.role in {Role.ADMINISTRATOR.value, Role.REVIEWER.value},
    )
    if not hits:
        hits = [c.as_dict() for c in retrieve(q, limit=limit)]
    return [CitationOut(**hit) for hit in hits]


@router.post("/documents", response_model=DocumentOut, status_code=201)
async def upload_document(
    payload: DocumentIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(Role.CREATOR)),
) -> KnowledgeDocument:
    document = await ingest_document(
        db,
        organization_id=user.organization_id,
        doc_id=payload.doc_id,
        title=payload.title,
        content=payload.content,
        source_path=payload.source_path,
        created_by=user.id,
        restricted=payload.restricted,
    )
    await db.commit()
    await db.refresh(document)
    return document


@router.get("/documents", response_model=list[DocumentOut])
async def list_documents(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[KnowledgeDocument]:
    result = await db.execute(
        select(KnowledgeDocument)
        .where(KnowledgeDocument.organization_id == user.organization_id)
        .order_by(KnowledgeDocument.updated_at.desc())
    )
    docs = list(result.scalars().all())
    if user.role not in {Role.ADMINISTRATOR.value, Role.REVIEWER.value}:
        docs = [d for d in docs if not d.restricted]
    return docs


@router.delete("/documents/{document_id}", status_code=204)
async def delete_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(Role.CREATOR)),
) -> None:
    document = await db.scalar(
        select(KnowledgeDocument).where(
            KnowledgeDocument.id == document_id,
            KnowledgeDocument.organization_id == user.organization_id,
        )
    )
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    from app.models.knowledge import KnowledgeChunk

    chunks = await db.execute(
        select(KnowledgeChunk).where(KnowledgeChunk.document_id == document.id)
    )
    for chunk in chunks.scalars().all():
        await db.delete(chunk)
    await db.delete(document)
    await db.commit()
