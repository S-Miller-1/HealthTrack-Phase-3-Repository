"""Persistent educational alerts; not clinical decision support."""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import String, ForeignKey, DateTime, UniqueConstraint, select
from sqlalchemy.orm import Mapped, mapped_column, Session
from app.database import Base, get_db
from app.models import Patient, User, VitalSigns, utcnow
from app.security import current_user, require_patient_access
from dashboard.monitor import classify

class Alert(Base):
    __tablename__ = "alerts"
    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="CASCADE"))
    vital_id: Mapped[int | None] = mapped_column(ForeignKey("vital_signs.id", ondelete="SET NULL"))
    severity: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(20), default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    __table_args__ = (UniqueConstraint("vital_id", name="uq_alert_vital"),)

def record_alert(db, vital):
    severity = classify(vital.systolic, vital.diastolic, vital.pulse)
    if severity != "normal":
        db.add(Alert(patient_id=vital.patient_id, vital_id=vital.id, severity=severity))
        db.commit()

router = APIRouter(tags=["Alerts"])

def authorized(db, user, patient_id):
    patient = db.get(Patient, patient_id)
    if patient is None:
        raise HTTPException(404, "Patient not found")
    require_patient_access(db, user, patient)
    if not patient.enrolled or not patient.monitoring_consent:
        raise HTTPException(403, "Monitoring consent required")

def serialize(a):
    return dict(id=a.id, patient_id=a.patient_id, vital_id=a.vital_id,
                severity=a.severity, status=a.status, created_at=a.created_at,
                updated_at=a.updated_at)

@router.get("/patients/{patient_id}/alerts")
def list_alerts(patient_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    authorized(db, user, patient_id)
    return [serialize(a) for a in db.scalars(select(Alert).where(Alert.patient_id == patient_id).order_by(Alert.id.desc()).limit(100))]

@router.post("/alerts/{alert_id}/{action}")
def transition(alert_id: int, action: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    from app.main import audit
    if user.role not in {"nurse", "clinician"}:
        raise HTTPException(403, "Assigned staff required")
    a = db.get(Alert, alert_id)
    if a is None:
        raise HTTPException(404, "Alert not found")
    authorized(db, user, a.patient_id)
    transitions = {"open": {"acknowledge": "acknowledged", "escalate": "escalated"},
                   "acknowledged": {"escalate": "escalated", "resolve": "resolved"},
                   "escalated": {"resolve": "resolved"}}
    target = transitions.get(a.status, {}).get(action)
    if not target:
        raise HTTPException(409, "Invalid alert transition")
    a.status = target
    a.updated_at = utcnow()
    audit(db, user, action, "alert")
    return serialize(a)
