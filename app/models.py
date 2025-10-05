from sqlalchemy import Column, String, Boolean, DateTime, Text, JSON, Enum as SQLEnum , ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base
import enum

# Enum for report status
class ReportStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class User(Base):
    __tablename__ = "users"
    
    # Clerk's user ID as primary key
    clerk_id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    reports = relationship("Report", back_populates="user", cascade="all, delete-orphan")





class Report(Base):
    __tablename__ = "reports"
    
    id = Column(String, primary_key=True, index=True)  # UUID
    user_clerk_id = Column(String, ForeignKey("users.clerk_id"), nullable=False, index=True)
    
    # Report metadata
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(SQLEnum(ReportStatus), default=ReportStatus.PENDING, nullable=False, index=True)
    
    # Evaluation data
    input_data = Column(JSON, nullable=True)  # Store the input/parameters for evaluation
    output_data = Column(JSON, nullable=True)  # Store the evaluation results
    
    # Metrics and scores (examples - adjust to your MAS evaluation needs)
    overall_score = Column(String, nullable=True)  # e.g., "85.5" or "A+"
    metrics = Column(JSON, nullable=True)  # Store detailed metrics as JSON
    
    # Additional fields
    evaluation_type = Column(String, nullable=True)  # e.g., "agent_performance", "system_reliability"
    agent_name = Column(String, nullable=True, index=True)  # Which agent was evaluated
    
    # Error handling
    error_message = Column(Text, nullable=True)
    
    # File references (if reports generate PDFs or other files)
    file_url = Column(String, nullable=True)
    file_type = Column(String, nullable=True)  # e.g., "pdf", "json", "csv"
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationship
    user = relationship("User", back_populates="reports")