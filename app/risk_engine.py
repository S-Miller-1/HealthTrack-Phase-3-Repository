"""Explainable, NON-CLINICAL hypertension demo risk scoring.

Scores are engineering demonstrations, not validated clinical thresholds,
probabilities of illness, diagnoses, or treatment instructions.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable

RISK_MODEL_VERSION = 'rules-1.0.0'
LABEL_COLORS = {'low':'#168465','moderate':'#B7791F','high':'#D85B28',
                'critical':'#B42332','insufficient_data':'#64748B'}

@dataclass(frozen=True)
class Reading:
    systolic: int
    diastolic: int
    pulse: int
    measured_at: datetime

@dataclass(frozen=True)
class Activity:
    steps: int
    active_minutes: int


def _add(items: list, code: str, metric: str, value, points: int, explanation: str):
    if points:
        items.append({'code': code, 'metric': metric, 'value': value,
                      'points': points, 'explanation': explanation})


def score_reading(current: Reading, window: list[Reading], activity: Activity | None = None) -> dict:
    """Score current sample with a recent history *through* current sample.

    Risk factor points are additive up to 100; extreme readings force critical.
    Missing activity does not default to poor activity.
    """
    items = []
    s, d, p = current.systolic, current.diastolic, current.pulse
    # Illustrative scoring bands. They are NOT clinical advice or a diagnosis.
    sp = 45 if s >= 180 else 35 if s >= 160 else 25 if s >= 140 else 16 if s >= 130 else 8 if s >= 120 else 0
    dp = 40 if d >= 120 else 30 if d >= 100 else 20 if d >= 90 else 8 if d >= 80 else 0
    pp = 15 if p < 55 or p > 115 else 8 if p < 60 or p > 100 else 0
    _add(items, 'systolic_band', 'systolic_mmHg', s, sp, 'Current systolic reading fell in a demonstration scoring band.')
    _add(items, 'diastolic_band', 'diastolic_mmHg', d, dp, 'Current diastolic reading fell in a demonstration scoring band.')
    _add(items, 'pulse_band', 'pulse_bpm', p, pp, 'Current pulse was outside the demonstration reference band.')
    window = sorted(window, key=lambda x:x.measured_at)[-5:]
    if len(window) >= 3:
        elevated = sum(v.systolic >= 140 or v.diastolic >= 90 for v in window)
        _add(items,'repeated_elevation','elevated_readings_last_5', elevated,
             10 if elevated >= 3 else 0, 'At least 3 of the last 5 available readings were elevated.')
    if len(window) >= 4:
        # Recent change is raw difference, not an age-/sex-adjusted risk association.
        delta = window[-1].systolic - window[0].systolic
        _add(items, 'rising_systolic', 'systolic_change_mmHg', delta, 7 if delta >= 15 else 0,
             'Systolic pressure rose by at least 15 mmHg across the recent sample window.')
    if activity is not None:
        _add(items, 'low_recorded_activity', 'steps_recent_day', activity.steps,
             5 if activity.steps < 3000 else 0,
             'Recorded activity was below the demonstration monitoring threshold; not a medical assessment.')
    total_points = sum(f['points'] for f in items)
    extreme = s >= 180 or d >= 120
    if extreme and total_points < 85:
        _add(items,'extreme_reading_override','extreme_pressure_flag',True,
             85-total_points,'An extreme reading raises the demo score to at least 85.')
        total_points = 85
    if total_points > 100:
        _add(items,'score_cap','points_above_maximum',total_points-100,
             100-total_points,'The sum of factor points is capped at 100.')
        total_points = 100
    score = total_points
    level = 'critical' if score >= 75 else 'high' if score >= 50 else 'moderate' if score >= 25 else 'low'
    recs = []
    if level in ('critical','high'):
        recs.append('System-generated suggestion: Flag this report for prompt review by the assigned healthcare professional under the clinic protocol.')
    elif level == 'moderate':
        recs.append('System-generated suggestion: Review the reading trend and confirm the measurement process at the next care-team check-in.')
    else:
        recs.append('System-generated suggestion: Continue recording measurements as directed by the treating care team.')
    if any(f['code']=='repeated_elevation' for f in items):
        recs.append('System-generated suggestion: Review repeated higher measurements together rather than interpreting a single reading alone.')
    if any(f['code']=='rising_systolic' for f in items):
        recs.append('System-generated suggestion: Confirm the observed increase with follow-up measurement and clinician review.')
    if any(f['code']=='low_recorded_activity' for f in items):
        recs.append('System-generated suggestion: Discuss the recorded activity pattern with the care team; check for missing data.')
    if extreme:
        recs.append('System-generated safety flag: Extreme values require human review against an approved escalation protocol; the software does not provide emergency triage.')
    return {'score':score,'level':level,'color':LABEL_COLORS[level],
            'factors':items,'recommendations':recs,'rules_version':RISK_MODEL_VERSION}


def assessment(readings: Iterable[Reading], activity: Activity | None = None,
               predictor=None) -> dict:
    ordered = sorted(readings, key=lambda x:x.measured_at)
    if not ordered:
        return {'score':None,'level':'insufficient_data','color':LABEL_COLORS['insufficient_data'],
                'factors':[],'recommendations':['System-generated suggestion: Add a valid measurement before assessment.'],
                'rules_version':RISK_MODEL_VERSION, 'trend': {'direction':'unavailable','points':[]},
                'prediction':{'probability':None,'status':'insufficient_data','model_version':None}}
    now_score = score_reading(ordered[-1],ordered[-5:],activity)
    history = []
    for idx, reading in enumerate(ordered[-30:]):
        real_index = max(0,len(ordered)-30)+idx
        item = score_reading(reading, ordered[max(0, real_index-4): real_index+1])
        history.append({'at':reading.measured_at.isoformat(),'score':item['score'], 'level':item['level']})
    if len(history) < 6:
        direction = 'insufficient_history'
    else:
        earlier = sum(x['score'] for x in history[-6:-3])/3
        later = sum(x['score'] for x in history[-3:])/3
        direction = 'increasing' if later-earlier > 5 else 'decreasing' if earlier-later > 5 else 'stable'
    prediction = {'probability':None,'status':'insufficient_history' if len(ordered)<5 else 'model_unavailable',
                  'model_version':None}
    if predictor is not None and len(ordered)>=5:
        prediction = predictor(ordered[-5:])
    return {**now_score,'trend':{'direction':direction,'points':history}, 'prediction':prediction}
