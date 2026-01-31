"""Workflow State model (for LangGraph persistence)."""
from sqlalchemy import Column, String, DateTime, JSON, Enum as SQLEnum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base


class WorkflowStatus(str, enum.Enum):
    """Workflow status enumeration."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class WorkflowState(Base):
    """Workflow State model for LangGraph persistence."""
    __tablename__ = "workflow_states"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workflow_id = Column(String, unique=True, nullable=False, index=True)
    pr_review_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    current_agent = Column(String)  # Current agent in workflow
    state_data = Column(JSON, default=dict)  # LangGraph state data
    status = Column(SQLEnum(WorkflowStatus), default=WorkflowStatus.PENDING, nullable=False, index=True)
    error = Column(Text)
    started_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    completed_at = Column(DateTime(timezone=True))
    
    def __repr__(self):
        return f"<WorkflowState(workflow_id={self.workflow_id}, status={self.status})>"
