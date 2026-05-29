import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    String, Text, DateTime, Float, Boolean, JSON, Integer, ForeignKey, Enum as SAEnum,
    Index, Table, Column,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
try:
    from pgvector.sqlalchemy import VECTOR
except ImportError:
    from sqlalchemy import Float
    VECTOR = Float

from app.database.base import Base, TimestampMixin, generate_uuid

import enum


class AgentStatus(str, enum.Enum):
    IDLE = "idle"
    BUSY = "busy"
    ERROR = "error"
    PAUSED = "paused"
    TERMINATED = "terminated"

class AgentType(str, enum.Enum):
    CTO = "cto"
    RESEARCH = "research"
    SUPPORT = "support"
    WORKFLOW = "workflow"
    MEMORY = "memory"
    CUSTOM = "custom"

class WorkflowStatus(str, enum.Enum):
    DRAFT = "draft"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ToolStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ERROR = "error"

class TaskPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


agent_workflow_association = Table(
    "agent_workflow",
    Base.metadata,
    Column("agent_id", UUID(as_uuid=False), ForeignKey("agents.id", ondelete="CASCADE"), primary_key=True),
    Column("workflow_id", UUID(as_uuid=False), ForeignKey("workflows.id", ondelete="CASCADE"), primary_key=True),
)

agent_tool_association = Table(
    "agent_tools",
    Base.metadata,
    Column("agent_id", UUID(as_uuid=False), ForeignKey("agents.id", ondelete="CASCADE"), primary_key=True),
    Column("tool_id", UUID(as_uuid=False), ForeignKey("tools.id", ondelete="CASCADE"), primary_key=True),
)


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    username: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(50), default="user")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    avatar_url: Mapped[Optional[str]] = mapped_column(String(500))
    preferences: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    last_login: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class Agent(Base, TimestampMixin):
    __tablename__ = "agents"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[AgentType] = mapped_column(SAEnum(AgentType), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[AgentStatus] = mapped_column(SAEnum(AgentStatus), default=AgentStatus.IDLE)
    system_prompt: Mapped[Optional[str]] = mapped_column(Text)
    model: Mapped[str] = mapped_column(String(255), default="qwen3:latest")
    temperature: Mapped[float] = mapped_column(Float, default=0.7)
    max_tokens: Mapped[int] = mapped_column(Integer, default=4096)
    config: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    user_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("users.id"))
    metadata_: Mapped[Optional[dict]] = mapped_column("metadata", JSONB, default=dict)

    user: Mapped[Optional["User"]] = relationship()
    workflows: Mapped[list["Workflow"]] = relationship(
        secondary=agent_workflow_association, back_populates="agents"
    )
    tools: Mapped[list["Tool"]] = relationship(
        secondary=agent_tool_association, back_populates="agents"
    )


class Session(Base, TimestampMixin):
    __tablename__ = "sessions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    title: Mapped[str] = mapped_column(String(500), default="New Session")
    status: Mapped[str] = mapped_column(String(50), default="active")
    context: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    user_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("users.id"))
    agent_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("agents.id"))

    user: Mapped[Optional["User"]] = relationship()
    agent: Mapped[Optional["Agent"]] = relationship()
    messages: Mapped[list["Message"]] = relationship(back_populates="session", cascade="all, delete-orphan")


class Message(Base, TimestampMixin):
    __tablename__ = "messages"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    agent_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("agents.id"))
    session_id: Mapped[str] = mapped_column(String, ForeignKey("sessions.id"))
    parent_message_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("messages.id"))
    reasoning: Mapped[Optional[str]] = mapped_column(Text)
    tools_used: Mapped[Optional[list]] = mapped_column(JSONB, default=list)
    tokens_used: Mapped[Optional[int]] = mapped_column(Integer)
    latency_ms: Mapped[Optional[int]] = mapped_column(Integer)
    model_used: Mapped[Optional[str]] = mapped_column(String(255))
    confidence_score: Mapped[Optional[float]] = mapped_column(Float)
    metadata_: Mapped[Optional[dict]] = mapped_column("metadata", JSONB, default=dict)

    session: Mapped["Session"] = relationship(back_populates="messages")
    agent: Mapped[Optional["Agent"]] = relationship()
    replies: Mapped[list["Message"]] = relationship(
        back_populates="parent_message",
        cascade="all, delete-orphan",
        remote_side="Message.id",
    )
    parent_message: Mapped[Optional["Message"]] = relationship(
        back_populates="replies", remote_side="Message.id"
    )


class Workflow(Base, TimestampMixin):
    __tablename__ = "workflows"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[WorkflowStatus] = mapped_column(SAEnum(WorkflowStatus), default=WorkflowStatus.DRAFT)
    definition: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    config: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    version: Mapped[str] = mapped_column(String(50), default="1.0.0")
    user_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("users.id"))
    metadata_: Mapped[Optional[dict]] = mapped_column("metadata", JSONB, default=dict)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    user: Mapped[Optional["User"]] = relationship()
    agents: Mapped[list["Agent"]] = relationship(
        secondary=agent_workflow_association, back_populates="workflows"
    )
    executions: Mapped[list["WorkflowExecution"]] = relationship(back_populates="workflow", cascade="all, delete-orphan")


class WorkflowExecution(Base, TimestampMixin):
    __tablename__ = "workflow_executions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    workflow_id: Mapped[str] = mapped_column(String, ForeignKey("workflows.id"))
    status: Mapped[str] = mapped_column(String(50), default="pending")
    trigger: Mapped[Optional[str]] = mapped_column(String(255))
    input_data: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    output_data: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    error: Mapped[Optional[str]] = mapped_column(Text)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    duration_ms: Mapped[Optional[int]] = mapped_column(Integer)
    metadata_: Mapped[Optional[dict]] = mapped_column("metadata", JSONB, default=dict)

    workflow: Mapped["Workflow"] = relationship(back_populates="executions")
    steps: Mapped[list["WorkflowStep"]] = relationship(back_populates="execution", cascade="all, delete-orphan")


class WorkflowStep(Base, TimestampMixin):
    __tablename__ = "workflow_steps"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    execution_id: Mapped[str] = mapped_column(String, ForeignKey("workflow_executions.id"))
    step_name: Mapped[str] = mapped_column(String(500))
    step_type: Mapped[str] = mapped_column(String(100))
    agent_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("agents.id"))
    status: Mapped[str] = mapped_column(String(50), default="pending")
    input_data: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    output_data: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    error: Mapped[Optional[str]] = mapped_column(Text)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    duration_ms: Mapped[Optional[int]] = mapped_column(Integer)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    metadata_: Mapped[Optional[dict]] = mapped_column("metadata", JSONB, default=dict)

    execution: Mapped["WorkflowExecution"] = relationship(back_populates="steps")
    agent: Mapped[Optional["Agent"]] = relationship()


class Tool(Base, TimestampMixin):
    __tablename__ = "tools"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    description: Mapped[str] = mapped_column(Text)
    schema: Mapped[dict] = mapped_column(JSONB, nullable=False)
    category: Mapped[str] = mapped_column(String(100), default="general")
    status: Mapped[ToolStatus] = mapped_column(SAEnum(ToolStatus), default=ToolStatus.ACTIVE)
    handler_type: Mapped[str] = mapped_column(String(50), default="python")
    handler_config: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    timeout: Mapped[int] = mapped_column(Integer, default=30)
    retry_count: Mapped[int] = mapped_column(Integer, default=2)
    is_system: Mapped[bool] = mapped_column(Boolean, default=False)
    metadata_: Mapped[Optional[dict]] = mapped_column("metadata", JSONB, default=dict)

    agents: Mapped[list["Agent"]] = relationship(
        secondary=agent_tool_association, back_populates="tools"
    )
    executions: Mapped[list["ToolExecution"]] = relationship(back_populates="tool", cascade="all, delete-orphan")


class ToolExecution(Base, TimestampMixin):
    __tablename__ = "tool_executions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    tool_id: Mapped[str] = mapped_column(String, ForeignKey("tools.id"))
    agent_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("agents.id"))
    session_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("sessions.id"))
    input_params: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    output_data: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    status: Mapped[str] = mapped_column(String(50), default="pending")
    error: Mapped[Optional[str]] = mapped_column(Text)
    duration_ms: Mapped[Optional[int]] = mapped_column(Integer)
    tokens_used: Mapped[Optional[int]] = mapped_column(Integer)
    cost: Mapped[Optional[float]] = mapped_column(Float)
    metadata_: Mapped[Optional[dict]] = mapped_column("metadata", JSONB, default=dict)

    tool: Mapped["Tool"] = relationship(back_populates="executions")
    agent: Mapped[Optional["Agent"]] = relationship()
    session: Mapped[Optional["Session"]] = relationship()


class MemoryEntry(Base, TimestampMixin):
    __tablename__ = "memory_entries"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    agent_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("agents.id"))
    session_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("sessions.id"))
    memory_type: Mapped[str] = mapped_column(String(50), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[Optional[list[float]]] = mapped_column(VECTOR(768))
    metadata_: Mapped[Optional[dict]] = mapped_column("metadata", JSONB, default=dict)
    importance: Mapped[float] = mapped_column(Float, default=0.5)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    agent: Mapped[Optional["Agent"]] = relationship()
    session: Mapped[Optional["Session"]] = relationship()

    __table_args__ = (
        Index("ix_memory_agent_type", "agent_id", "memory_type"),
        Index("ix_memory_embedding", "embedding", postgresql_using="ivfflat"),
    )


class Document(Base, TimestampMixin):
    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    filename: Mapped[str] = mapped_column(String(500), nullable=False)
    content_type: Mapped[str] = mapped_column(String(100))
    file_size: Mapped[int] = mapped_column(Integer)
    content: Mapped[Optional[str]] = mapped_column(Text)
    metadata_: Mapped[Optional[dict]] = mapped_column("metadata", JSONB, default=dict)
    status: Mapped[str] = mapped_column(String(50), default="pending")
    chunk_count: Mapped[int] = mapped_column(Integer, default=0)
    user_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("users.id"))

    user: Mapped[Optional["User"]] = relationship()
    chunks: Mapped[list["DocumentChunk"]] = relationship(back_populates="document", cascade="all, delete-orphan")


class DocumentChunk(Base, TimestampMixin):
    __tablename__ = "document_chunks"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    document_id: Mapped[str] = mapped_column(String, ForeignKey("documents.id"))
    content: Mapped[str] = mapped_column(Text, nullable=False)
    chunk_index: Mapped[int] = mapped_column(Integer)
    embedding: Mapped[Optional[list[float]]] = mapped_column(VECTOR(768))
    metadata_: Mapped[Optional[dict]] = mapped_column("metadata", JSONB, default=dict)

    document: Mapped["Document"] = relationship(back_populates="chunks")

    __table_args__ = (
        Index("ix_doc_chunk_embedding", "embedding", postgresql_using="ivfflat"),
    )


class TraceSpan(Base, TimestampMixin):
    __tablename__ = "trace_spans"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    trace_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    parent_span_id: Mapped[Optional[str]] = mapped_column(String(255))
    span_name: Mapped[str] = mapped_column(String(500), nullable=False)
    span_type: Mapped[str] = mapped_column(String(100))
    agent_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("agents.id"))
    workflow_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("workflows.id"))
    execution_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("workflow_executions.id"))
    status: Mapped[str] = mapped_column(String(50), default="ok")
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    end_time: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    duration_ms: Mapped[Optional[int]] = mapped_column(Integer)
    input_data: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    output_data: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    tokens_used: Mapped[Optional[int]] = mapped_column(Integer)
    cost: Mapped[Optional[float]] = mapped_column(Float)
    error: Mapped[Optional[str]] = mapped_column(Text)
    metadata_: Mapped[Optional[dict]] = mapped_column("metadata", JSONB, default=dict)


class MetricEvent(Base, TimestampMixin):
    __tablename__ = "metric_events"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    metric_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    metric_type: Mapped[str] = mapped_column(String(50))
    value: Mapped[float] = mapped_column(Float, nullable=False)
    tags: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    agent_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("agents.id"))
    workflow_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("workflows.id"))
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.now)


class AuditLog(Base, TimestampMixin):
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    action: Mapped[str] = mapped_column(String(255), nullable=False)
    resource: Mapped[str] = mapped_column(String(255))
    resource_id: Mapped[Optional[str]] = mapped_column(String(255))
    user_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("users.id"))
    agent_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("agents.id"))
    details: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    ip_address: Mapped[Optional[str]] = mapped_column(String(50))
    user_agent: Mapped[Optional[str]] = mapped_column(String(500))

    user: Mapped[Optional["User"]] = relationship()


class Event(Base, TimestampMixin):
    __tablename__ = "events"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    event_type: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    source: Mapped[str] = mapped_column(String(255))
    source_id: Mapped[Optional[str]] = mapped_column(String(255))
    data: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    correlation_id: Mapped[Optional[str]] = mapped_column(String(255))
    causation_id: Mapped[Optional[str]] = mapped_column(String(255))


class QueueTask(Base, TimestampMixin):
    __tablename__ = "queue_tasks"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    task_type: Mapped[str] = mapped_column(String(255), nullable=False)
    queue: Mapped[str] = mapped_column(String(100), default="default")
    priority: Mapped[TaskPriority] = mapped_column(SAEnum(TaskPriority), default=TaskPriority.MEDIUM)
    status: Mapped[TaskStatus] = mapped_column(SAEnum(TaskStatus), default=TaskStatus.PENDING)
    payload: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    result: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    error: Mapped[Optional[str]] = mapped_column(Text)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    max_retries: Mapped[int] = mapped_column(Integer, default=3)
    scheduled_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    agent_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("agents.id"))

    agent: Mapped[Optional["Agent"]] = relationship()
