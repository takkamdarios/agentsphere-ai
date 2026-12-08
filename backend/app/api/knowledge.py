"""Knowledge retrieval API with traceable citations."""

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from app.core.deps import get_current_user
from app.models.user import User
from app.services.rag import retrieve

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


class CitationOut(BaseModel):
    doc_id: str
    title: str
    excerpt: str
    path: str
    score: float
    citation: str


@router.get("/search", response_model=list[CitationOut])
async def search_knowledge(
    q: str = Query(min_length=1, max_length=500),
    limit: int = Query(default=3, ge=1, le=10),
    user: User = Depends(get_current_user),
) -> list[CitationOut]:
    _ = user  # auth boundary; org-scoped corpus in future
    return [CitationOut(**c.as_dict()) for c in retrieve(q, limit=limit)]
