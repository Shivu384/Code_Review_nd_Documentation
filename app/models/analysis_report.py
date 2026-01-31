"""Analysis Report model."""
from sqlalchemy import Column, String, DateTime, JSON, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.core.database import Base


class AnalysisReport(Base):
    """Analysis Report model."""
    __tablename__ = "analysis_reports"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pr_review_id = Column(UUID(as_uuid=True), ForeignKey("pr_reviews.id"), nullable=False, index=True)
    file_path = Column(String, nullable=False, index=True)
    language = Column(String, nullable=False)  # python, javascript, etc.
    findings = Column(JSON, default=list)  # List of finding IDs (normalized)
    metrics = Column(JSON, default=dict)  # Complexity, coverage, etc.
    summary = Column(Text)
    generated_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    pr_review = relationship("PRReview", backref="analysis_reports")
    finding_objects = relationship("Finding", back_populates="analysis_report")
    
    def __repr__(self):
        return f"<AnalysisReport(file_path={self.file_path}, language={self.language})>"
