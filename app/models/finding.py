"""Finding model."""
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base


class Severity(str, enum.Enum):
    """Finding severity enumeration."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class Category(str, enum.Enum):
    """Finding category enumeration."""
    SECURITY = "security"
    QUALITY = "quality"
    STYLE = "style"
    PERFORMANCE = "performance"
    DOCUMENTATION = "documentation"
    BUG = "bug"


class Finding(Base):
    """Finding model."""
    __tablename__ = "findings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    analysis_report_id = Column(UUID(as_uuid=True), ForeignKey("analysis_reports.id"), nullable=False, index=True)
    severity = Column(SQLEnum(Severity), nullable=False, index=True)
    category = Column(SQLEnum(Category), nullable=False)
    rule = Column(String, nullable=False)  # Linter rule ID
    message = Column(Text, nullable=False)
    file_path = Column(String, nullable=False, index=True)
    line = Column(Integer, nullable=False)
    column = Column(Integer)
    fix_suggestion = Column(Text)
    tool = Column(String, nullable=False)  # pylint, bandit, semgrep, etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    analysis_report = relationship("AnalysisReport", back_populates="finding_objects")
    
    def __repr__(self):
        return f"<Finding(severity={self.severity}, rule={self.rule}, line={self.line})>"
