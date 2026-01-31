"""Review Comment model."""
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text, Boolean, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base
from app.models.finding import Severity, Category


class CommentSide(str, enum.Enum):
    """Comment side enumeration (for GitHub diff)."""
    LEFT = "LEFT"
    RIGHT = "RIGHT"


class ReviewComment(Base):
    """Review Comment model."""
    __tablename__ = "review_comments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pr_review_id = Column(UUID(as_uuid=True), ForeignKey("pr_reviews.id"), nullable=False, index=True)
    file_path = Column(String, nullable=False)
    line = Column(Integer, nullable=False)
    side = Column(SQLEnum(CommentSide), nullable=False)
    severity = Column(SQLEnum(Severity), nullable=False, index=True)
    category = Column(SQLEnum(Category), nullable=False)
    body = Column(Text, nullable=False)  # Markdown content
    suggestion = Column(Text)  # Optional code fix suggestion
    posted = Column(Boolean, default=False, nullable=False, index=True)
    posted_at = Column(DateTime(timezone=True))
    github_comment_id = Column(String)  # GitHub comment ID after posting
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    pr_review = relationship("PRReview", backref="review_comments")
    
    def __repr__(self):
        return f"<ReviewComment(file_path={self.file_path}, line={self.line}, posted={self.posted})>"
