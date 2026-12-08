"""Persistent conversation memory with owner/workspace isolation."""

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.models.workflow import Conversation, ConversationMessage
from app.services.audit import record_audit

router = APIRouter(prefix="/conversations", tags=["conversations"])


class ConversationCreate(BaseModel):
    title: str = Field(default="Conversation", max_length=200)
    agent_id: str | None = None


class MessageCreate(BaseModel):
    role: str = Field(pattern="^(user|assistant|system)$")
    content: str = Field(min_length=1, max_length=20000)
    metadata: dict = Field(default_factory=dict)


class ConversationOut(BaseModel):
    id: str
    organization_id: str
    owner_id: str
    title: str
    agent_id: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class MessageOut(BaseModel):
    id: str
    conversation_id: str
    role: str
    content: str
    metadata_json: dict
    created_at: datetime

    model_config = {"from_attributes": True}


@router.get("", response_model=list[ConversationOut])
async def list_conversations(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Conversation]:
    result = await db.execute(
        select(Conversation)
        .where(
            Conversation.organization_id == user.organization_id,
            Conversation.owner_id == user.id,
        )
        .order_by(Conversation.updated_at.desc())
    )
    return list(result.scalars().all())


@router.post("", response_model=ConversationOut, status_code=201)
async def create_conversation(
    payload: ConversationCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Conversation:
    row = Conversation(
        organization_id=user.organization_id,
        owner_id=user.id,
        title=payload.title,
        agent_id=payload.agent_id,
    )
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return row


@router.get("/{conversation_id}/messages", response_model=list[MessageOut])
async def list_messages(
    conversation_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[ConversationMessage]:
    conversation = await db.scalar(
        select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.organization_id == user.organization_id,
            Conversation.owner_id == user.id,
        )
    )
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    result = await db.execute(
        select(ConversationMessage)
        .where(ConversationMessage.conversation_id == conversation_id)
        .order_by(ConversationMessage.created_at.asc())
    )
    return list(result.scalars().all())


@router.post("/{conversation_id}/messages", response_model=MessageOut, status_code=201)
async def add_message(
    conversation_id: str,
    payload: MessageCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ConversationMessage:
    conversation = await db.scalar(
        select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.organization_id == user.organization_id,
            Conversation.owner_id == user.id,
        )
    )
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    message = ConversationMessage(
        organization_id=user.organization_id,
        conversation_id=conversation_id,
        role=payload.role,
        content=payload.content,
        metadata_json=payload.metadata,
    )
    conversation.updated_at = datetime.now(UTC)
    db.add(message)
    await db.commit()
    await db.refresh(message)
    return message


@router.delete("/{conversation_id}", status_code=204)
async def delete_conversation(
    conversation_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    conversation = await db.scalar(
        select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.organization_id == user.organization_id,
            Conversation.owner_id == user.id,
        )
    )
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = await db.execute(
        select(ConversationMessage).where(ConversationMessage.conversation_id == conversation_id)
    )
    for message in messages.scalars().all():
        await db.delete(message)
    await db.delete(conversation)
    await record_audit(
        db,
        organization_id=user.organization_id,
        actor_id=user.id,
        action="conversation_deleted",
        resource_type="conversation",
        resource_id=conversation_id,
        details={},
    )
    await db.commit()
