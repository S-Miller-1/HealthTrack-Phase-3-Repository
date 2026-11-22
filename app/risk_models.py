"""Append-only risk assessment snapshots, registered with SQLAlchemy Base."""
from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base
from .models import utcnow

class RiskAssessment(Base):
    __tablename__ = 'risk_assessments'
    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey('patients.id',ondelete='CASCADE'),nullable=False)
    source_vital_id: Mapped[int | None] = mapped_column(ForeignKey('vital_signs.id',ondelete='SET NULL'),nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=utcnow,nullable=False)
    score: Mapped[int | None] = mapped_column(Integer,nullable=True)
    level: Mapped[str] = mapped_column(String(32),nullable=False)
    rules_version: Mapped[str] = mapped_column(String(32),nullable=False)
    result_json: Mapped[str] = mapped_column(Text,nullable=False)
    __table_args__ = (Index('ix_risk_patient_created','patient_id','created_at'),)
