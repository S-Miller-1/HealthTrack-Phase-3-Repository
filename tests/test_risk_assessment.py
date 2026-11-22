"""Run inside HealthTrack repo: python -m pytest tests/test_risk_assessment.py -v"""
from datetime import datetime, timedelta, timezone
import csv, io
import pytest
from app.risk_engine import Reading, Activity, assessment, score_reading
from app.risk_ml import features, load_model, predict


def reading(s,d,p=73,day=0):
    return Reading(s,d,p,datetime(2026,9,1,tzinfo=timezone.utc)+timedelta(days=day))


def test_missing_data_not_low_risk():
    result=assessment([])
    assert result['score'] is None and result['level']=='insufficient_data'


def test_explainable_contributions_and_labels():
    data=[reading(148,94,day=i) for i in range(5)]
    result=assessment(data,Activity(2200,15))
    assert result['level'] in ('high','critical')
    assert result['score']==min(100,sum(x['points'] for x in result['factors']))
    assert any(x['code']=='repeated_elevation' for x in result['factors'])
    assert all(r.startswith('System-generated') for r in result['recommendations'])


def test_extreme_reading_produces_flag():
    result=assessment([reading(185,121)])
    assert result['level']=='critical' and result['score']>=85
    assert result['score']==sum(item['points'] for item in result['factors'])


def test_cap_keeps_contributions_reconcilable():
    data=[reading(168+i*4,108+i*3,p=135,day=i) for i in range(5)]
    output=assessment(data,Activity(500,2))
    assert output['score']==100
    assert sum(f['points'] for f in output['factors'])==100
    assert any(f['code']=='score_cap' for f in output['factors'])


def test_trend_history_chronological():
    data=[reading(128+i*2,81+i,day=i) for i in range(9)]
    result=assessment(data)
    assert len(result['trend']['points'])==9
    assert result['trend']['direction'] in ('increasing','stable','decreasing')
    assert result['trend']['points'][0]['at']<result['trend']['points'][-1]['at']


def test_prediction_model_reproducible_and_bounded():
    model=load_model()
    assert model is not None
    data=[reading(125+i*2,79+i,day=i) for i in range(5)]
    assert len(features(data))==len(model['feature_names'])
    a=predict(data,model); b=predict(data,model)
    assert a==b and 0<=a['probability']<=1


def test_prediction_requires_five_readings():
    with pytest.raises(ValueError):
        features([reading(120,79)])


def _vital(i,s=151,d=94,p=75):
    return {'systolic':s,'diastolic':d,'pulse':p,
            'measured_at':(datetime.now(timezone.utc)-timedelta(hours=7-i)).isoformat(),'source':'manual'}


def test_assessment_endpoints_and_csv(demo,auth):
    client=demo['client']; pid=demo['patient_id']
    no_records=client.get(f'/patients/{pid}/risks/latest',headers=auth('patient'))
    assert no_records.status_code==404
    for i in range(5):
        posted=client.post(f'/patients/{pid}/vitals',json=_vital(i),headers=auth('patient'))
        assert posted.status_code==201,posted.text
    assessed=client.post(f'/patients/{pid}/risks/assess',headers=auth('patient'))
    assert assessed.status_code==201,assessed.text
    payload=assessed.json()
    assert payload['patient_id']==pid and 0<=payload['score']<=100
    assert len(payload['trend']['points'])==5
    assert payload['prediction']['status']=='synthetic_demo_prediction'
    latest=client.get(f'/patients/{pid}/risks/latest',headers=auth('nurse'))
    assert latest.status_code==200 and latest.json()['assessment_id']==payload['assessment_id']
    blocked=client.get(f'/patients/{pid}/risks',headers=auth('other'))
    assert blocked.status_code==403
    blocked_admin=client.get(f'/patients/{pid}/risks/report',headers=auth('admin'))
    assert blocked_admin.status_code==403
    report=client.get(f'/patients/{pid}/risks/report',headers=auth('patient'))
    assert report.status_code==200
    assert report.json()['latest']['level'] in ('low','moderate','high','critical')
    export=client.get(f'/patients/{pid}/risks/report.csv',headers=auth('patient'))
    assert export.status_code==200 and 'no-store'==export.headers['cache-control']
    rows=list(csv.DictReader(io.StringIO(export.text)))
    assert len(rows)>=1 and rows[-1]['patient_id']==str(pid)


def test_consent_revoked_denies_new_risk(demo,auth):
    client=demo['client']; pid=demo['patient_id']
    response=client.patch(f'/patients/{pid}',headers=auth('admin'),json={'monitoring_consent':False})
    assert response.status_code==200
    blocked=client.post(f'/patients/{pid}/risks/assess',headers=auth('patient'))
    assert blocked.status_code==403
    assert client.get(f'/patients/{pid}/risks',headers=auth('patient')).status_code==403
