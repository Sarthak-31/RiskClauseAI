from sqlalchemy import create_engine, Column, String, DateTime, Text, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import enum
from app.config import settings

DATABASE_URL = f"postgresql://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ApprovalStatus(enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    UNDER_REVIEW = "under_review"

class ApprovalRequest(Base):
    __tablename__ = "approval_requests"
    
    request_id = Column(String, primary_key=True, index=True)
    contract_name = Column(String, nullable=False)
    contract_type = Column(String, nullable=False)
    risk_level = Column(String, nullable=False)
    risk_summary = Column(Text, nullable=False)
    requester = Column(String, nullable=False)
    status = Column(SQLEnum(ApprovalStatus), default=ApprovalStatus.PENDING)
    additional_notes = Column(Text, nullable=True)
    approved_by = Column(String, nullable=True)
    approval_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=True)

class ReviewHistory(Base):
    __tablename__ = "review_history"
    
    review_id = Column(String, primary_key=True, index=True)
    contract_name = Column(String, nullable=False)
    contract_type = Column(String, nullable=False)
    overall_risk_level = Column(String, nullable=False)
    detected_clauses = Column(Text, nullable=False)
    risk_assessment = Column(Text, nullable=False)
    recommendations = Column(Text, nullable=False)
    reviewed_by = Column(String, default="AI Agent")
    created_at = Column(DateTime, default=datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
