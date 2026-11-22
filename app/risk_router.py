"""Authenticated FastAPI risk scoring, report history, and CSV exports."""
from __future__ import annotations
import csv, io, json, uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from .database import get_db
from .models import User, Patient, AuditEvent
from .security import current_user, require_patient_access
from .risk_models import RiskAssessment
from .risk_service import assess_patient, risk_history, snapshot

router=APIRouter(prefix='/patients/{patient_id}/risks',tags=['Risk assessments'])

def protected(db:Session,user:User,patient_id:int) -> Patient:
    patient=db.get(Patient,patient_id)
    if patient is None:
        raise HTTPException(404,'Patient not found')
    require_patient_access(db,user,patient)
    if not patient.enrolled or not patient.monitoring_consent:
        raise HTTPException(403,'Active enrollment and monitoring consent required')
    return patient

def audit(db:Session,user:User,action:str):
    try:
        db.add(AuditEvent(user_id=user.id,action=action,resource='risk_assessments',
                          correlation_id=str(uuid.uuid4())))
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(503,'Audit service unavailable')

@router.post('/assess',status_code=201)
def assess_risk(patient_id:int,db:Session=Depends(get_db),user:User=Depends(current_user)):
    protected(db,user,patient_id)
    result=assess_patient(db,patient_id)
    audit(db,user,'assess')
    return result

@router.get('')
def list_risks(patient_id:int,limit:int=Query(50,ge=1,le=100),
               db:Session=Depends(get_db),user:User=Depends(current_user)):
    protected(db,user,patient_id)
    values=risk_history(db,patient_id,limit=limit)
    audit(db,user,'read')
    return {'patient_id':patient_id,'assessments':values,'count':len(values)}

@router.get('/latest')
def latest_risk(patient_id:int,db:Session=Depends(get_db),user:User=Depends(current_user)):
    protected(db,user,patient_id)
    rows=risk_history(db,patient_id,limit=1)
    if not rows:
        raise HTTPException(404,'No stored risk assessments. POST /assess first.')
    audit(db,user,'read')
    return rows[0]

@router.get('/report')
def report_json(patient_id:int,db:Session=Depends(get_db),user:User=Depends(current_user)):
    patient=protected(db,user,patient_id)
    reports=risk_history(db,patient_id,limit=100)
    if not reports:
        raise HTTPException(404,'No stored risk assessments')
    audit(db,user,'export')
    return {'header':{'project':'HealthTrack','report_type':'Risk Assessment',
                      'patient_id':patient_id,'patient_name':patient.full_name,
                      'status':'DEMONSTRATION ONLY — NOT FOR CLINICAL USE'},
            'latest':reports[0],
            'trend':[{'created_at':r['created_at'],'score':r['score'],'level':r['level']}
                     for r in reversed(reports)],
            'notice':'All suggestions are system-generated. Human review is required.'}

def csv_safe(value):
    text='' if value is None else str(value)
    return "'"+text if text.lstrip().startswith(('=','+','-','@','\t','\r')) else text

@router.get('/report.csv')
def report_csv(patient_id:int,db:Session=Depends(get_db),user:User=Depends(current_user)):
    protected(db,user,patient_id)
    rows=risk_history(db,patient_id,limit=100)
    if not rows:
        raise HTTPException(404,'No stored risk assessments')
    buffer=io.StringIO(newline='')
    writer=csv.writer(buffer)
    writer.writerow(['assessment_id','created_at','patient_id','score','risk_level',
                     'rules_version','trend_direction','prediction_probability',
                     'prediction_status','contributing_factors','system_generated_suggestions'])
    for r in reversed(rows):
        writer.writerow([csv_safe(r.get('assessment_id')),csv_safe(r.get('created_at')),
                         patient_id,csv_safe(r['score']),csv_safe(r['level']),
                         csv_safe(r['rules_version']),csv_safe(r['trend']['direction']),
                         csv_safe(r['prediction']['probability']),csv_safe(r['prediction']['status']),
                         csv_safe(json.dumps(r['factors'],sort_keys=True)),
                         csv_safe(' | '.join(r['recommendations']))])
    audit(db,user,'export')
    buffer.seek(0)
    return StreamingResponse(iter([buffer.getvalue()]),media_type='text/csv',
        headers={'Content-Disposition':f'attachment; filename="healthtrack-risk-{patient_id}.csv"',
                 'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})
