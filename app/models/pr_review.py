"""PR Review model."""
from sqlalchemy import Column, String, DateTime, JSON, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base


class ReviewStatus(str, enum.Enum):
    """Review status enumeration."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class PRReview(Base):
    """PR Review model."""
    __tablename__ = "pr_reviews"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pr_id = Column(String, nullable=False, index=True)
    repo_id = Column(String, nullable=False, index=True)
    base_sha = Column(String, nullable=False)
    head_sha = Column(String, nullable=False)
    author = Column(String, nullable=False)
    files_changed = Column(JSON, nullable=False)  # List of file paths
    diff = Column(String)  # Unified diff format
    status = Column(SQLEnum(ReviewStatus), default=ReviewStatus.PENDING, nullable=False)
    pr_metadata = Column(JSON, default=dict)  # Additional PR metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<PRReview(pr_id={self.pr_id}, repo_id={self.repo_id}, status={self.status})>"
