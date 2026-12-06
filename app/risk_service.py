"""Database adapter that leaves Phase 3 patients/vitals/activities unchanged."""
from __future__ import annotations
import json
from sqlalchemy import case
from sqlalchemy.orm import Session
from .models import VitalSigns, ActivityData
from .risk_models import RiskAssessment
from .risk_engine import Reading, Activity, assessment
from .risk_ml import predictor


def assess_patient(db: Session, patient_id: int, *, store: bool = True) -> dict:
    """Compute and optionally persist a new immutable point-in-time result.

    Caller MUST verify patient authorization and active consent before invoking.
    """
    vitals = list(reversed(db.query(VitalSigns).filter_by(patient_id=patient_id)
                           .order_by(VitalSigns.measured_at.desc(),VitalSigns.id.desc())
                           .limit(30).all()))
    latest_activity=(db.query(ActivityData).filter_by(patient_id=patient_id)
                     .order_by(ActivityData.activity_date.desc()).first())
    records=[Reading(v.systolic,v.diastolic,v.pulse,v.measured_at) for v in vitals]
    # Do not penalize patients for missing or stale activity records.
    fresh_activity = (bool(vitals) and latest_activity is not None and
                      0 <= (vitals[-1].measured_at.date()-latest_activity.activity_date).days <= 7)
    act=(Activity(latest_activity.steps,latest_activity.active_minutes) if fresh_activity else None)
    result=assessment(records,act,predictor=predictor)
    result['patient_id']=patient_id
    result['source_vital_id']=vitals[-1].id if vitals else None
    if store:
        row=RiskAssessment(patient_id=patient_id,source_vital_id=result['source_vital_id'],
                           score=result['score'],level=result['level'],
                           rules_version=result['rules_version'],
                           result_json=json.dumps(result,sort_keys=True))
        db.add(row)
        db.commit()
        db.refresh(row)
        return {**result,'assessment_id':row.id,'created_at':row.created_at.isoformat()}
    return result


def snapshot(row: RiskAssessment) -> dict:
    content=json.loads(row.result_json)
    return {**content,'assessment_id':row.id,'created_at':row.created_at.isoformat()}


def risk_history(db: Session,patient_id: int,limit: int=100) -> list[dict]:
    rows=(db.query(RiskAssessment).filter_by(patient_id=patient_id)
          .order_by(RiskAssessment.created_at.desc(),RiskAssessment.id.desc()).limit(limit).all())
    return [snapshot(row) for row in rows]



def risk_report(db: Session, patient_id: int, limit: int = 100):
    """Retrieve full details only for the latest assessment."""
    latest_id = (
        db.query(RiskAssessment.id)
        .filter(RiskAssessment.patient_id == patient_id)
        .order_by(RiskAssessment.created_at.desc(), RiskAssessment.id.desc())
        .limit(1)
        .correlate(None)
        .scalar_subquery()
    )

    rows = (
        db.query(
            RiskAssessment.id,
            RiskAssessment.created_at,
            RiskAssessment.score,
            RiskAssessment.level,
            case(
                (RiskAssessment.id == latest_id, RiskAssessment.result_json),
                else_=None
            ).label("result_json")
        )
        .filter(RiskAssessment.patient_id == patient_id)
        .order_by(RiskAssessment.created_at.desc(), RiskAssessment.id.desc())
        .limit(limit)
        .all()
    )

    if not rows:
        return None

    latest = snapshot(rows[0])
    trend = [
        {
            "created_at": row.created_at.isoformat(),
            "score": row.score,
            "level": row.level
        }
        for row in reversed(rows)
    ]

    return {"latest": latest, "trend": trend}
