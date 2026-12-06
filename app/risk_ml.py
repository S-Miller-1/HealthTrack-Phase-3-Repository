"""Portable JSON logistic model inference without pickle or training dependencies."""
from __future__ import annotations
from datetime import timezone
from pathlib import Path
import json, math
from functools import lru_cache
from .risk_engine import Reading

MODEL_FILE = Path(__file__).resolve().parents[1]/'artifacts'/'risk_model_v1.json'
FEATURE_NAMES = [
    'systolic_mean5','diastolic_mean5','pulse_mean5',
    'systolic_last','diastolic_last','systolic_slope4','diastolic_slope4',
    'systolic_max5','diastolic_max5','elevated_count5']


def features(readings: list[Reading]) -> list[float]:
    if len(readings) < 5:
        raise ValueError('At least five historical readings required')
    r = sorted(readings,key=lambda v:v.measured_at)[-5:]
    return [sum(v.systolic for v in r)/5, sum(v.diastolic for v in r)/5,
            sum(v.pulse for v in r)/5, r[-1].systolic,r[-1].diastolic,
            (r[-1].systolic-r[0].systolic)/4,(r[-1].diastolic-r[0].diastolic)/4,
            max(v.systolic for v in r),max(v.diastolic for v in r),
            sum(v.systolic>=140 or v.diastolic>=90 for v in r)]


def load_model(path: Path=MODEL_FILE) -> dict | None:
    if not path.is_file():
        return None
    payload=json.loads(path.read_text(encoding='utf8'))
    if payload.get('feature_names') != FEATURE_NAMES or len(payload.get('coefficients',[]))!=len(FEATURE_NAMES):
        raise ValueError('Incompatible predictive model feature schema')
    if (not all(math.isfinite(float(x)) for k in ('coefficients','mean','scale') for x in payload[k])
            or not math.isfinite(float(payload['intercept']))
            or any(float(x)<=0 for x in payload['scale'])):
        raise ValueError('Invalid model parameters')
    return payload


def predict(readings: list[Reading], model: dict) -> dict:
    xs=features(readings)
    z=float(model['intercept'])+sum(coef*(x-mean)/std for x,mean,std,coef in zip(xs,model['mean'],model['scale'],model['coefficients']))
    prob=1/(1+math.exp(-max(-40,min(40,z))))
    return {'probability':round(prob,4),'status':'synthetic_demo_prediction',
            'model_version':model['model_version'],
            'target':'next-recorded-reading at or above illustrative 140/90 band',
            'note':'Synthetic-data validation only; not a clinically calibrated probability.'}


@lru_cache(maxsize=4)
def _cached_model(path, modified_ns, size):
    return load_model(path)


def get_cached_model(path=None):
    path = Path(path) if path is not None else MODEL_FILE
    try:
        info = path.stat()
    except FileNotFoundError:
        return None

    return _cached_model(path, info.st_mtime_ns, info.st_size)


def predictor(readings: list[Reading]):
    model=get_cached_model()
    return (predict(readings,model) if model is not None else
            {'probability':None,'status':'model_unavailable','model_version':None})
