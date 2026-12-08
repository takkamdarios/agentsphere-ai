"""Agent configuration and run schemas."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class AgentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str = ""
    icon: str = "bot"
    department: str = "IT"
    instructions: str = ""
    provider: str = "mock"
    model: str = "mock-deterministic"
    model_params: dict[str, Any] = Field(default_factory=dict)
    knowledge_sources: list[str] = Field(default_factory=list)
    allowed_tools: list[str] = Field(default_factory=list)
    memory_enabled: bool = True
    timeout_seconds: int = Field(default=120, ge=10, le=600)
    max_steps: int = Field(default=20, ge=1, le=100)
    max_tokens: int = Field(default=8000, ge=256, le=128000)
    max_cost_usd: float = Field(default=0.5, ge=0.0, le=50.0)
    approval_required_tools: list[str] = Field(default_factory=list)
    visibility: str = "organization"
    workflow: dict[str, Any] = Field(default_factory=dict)


class AgentUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    instructions: str | None = None
    provider: str | None = None
    model: str | None = None
    model_params: dict[str, Any] | None = None
    knowledge_sources: list[str] | None = None
    allowed_tools: list[str] | None = None
    approval_required_tools: list[str] | None = None
    visibility: str | None = None
    status: str | None = None
    workflow: dict[str, Any] | None = None


class AgentOut(BaseModel):
    id: str
    organization_id: str
    name: str
    description: str
    icon: str
    department: str
    owner_id: str
    instructions: str
    provider: str
    model: str
    model_params: dict[str, Any]
    knowledge_sources: list[str]
    allowed_tools: list[str]
    memory_enabled: bool
    timeout_seconds: int
    max_steps: int
    max_tokens: int
    max_cost_usd: float
    approval_required_tools: list[str]
    visibility: str
    version: int
    status: str
    workflow: dict[str, Any]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AgentRunRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=8000)


class AgentRunOut(BaseModel):
    id: str
    organization_id: str
    agent_id: str
    requested_by: str
    status: str
    input_prompt: str
    result_summary: str
    events: list[dict[str, Any]]
    sources: list[dict[str, Any]]
    error: str | None
    estimated_tokens: int
    estimated_cost_usd: float
    duration_ms: int
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class DashboardStats(BaseModel):
    agent_count: int
    execution_count: int
    success_count: int
    failure_count: int
    pending_approvals: int
    avg_duration_ms: float
    estimated_consumption_usd: float
    seeded: bool = True
