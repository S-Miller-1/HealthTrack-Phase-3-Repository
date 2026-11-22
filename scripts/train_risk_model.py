"""Reproducible, leakage-aware synthetic-only forecast training.

NO patient data, outside datasets, or clinical validation is claimed.
Run: python -m scripts.train_risk_model from the integrated repo root.
"""
from __future__ import annotations
import json, math
from datetime import datetime,timedelta,timezone
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score,precision_score,recall_score,f1_score,roc_auc_score,brier_score_loss,confusion_matrix
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from app.risk_engine import Reading
from app.risk_ml import FEATURE_NAMES,features

ROOT=Path(__file__).resolve().parents[1]

def synthetic_patient_dataset(n_patients:int=650,seed:int=699):
    rng=np.random.default_rng(seed)
    xs=[]; ys=[]; groups=[]; baseline=[]
    origin=datetime(2026,1,1,tzinfo=timezone.utc)
    for patient in range(n_patients):
        systolic_base=float(rng.normal(133,17))
        diastolic_base=float(rng.normal(83,10))
        pulse_base=float(rng.normal(76,12))
        slope=float(rng.normal(0,1.15))
        dia_slope=float(rng.normal(0,.65))
        episode_start=int(rng.integers(3,12))
        episode_magnitude=float(rng.choice([0,0,0,0,8,15,22]))
        reading=[]
        for day in range(16):
            episode=(episode_magnitude if episode_start<=day<episode_start+4 else 0)
            s=int(round(np.clip(systolic_base+day*slope+episode+rng.normal(0,6),80,230)))
            d=int(round(np.clip(diastolic_base+day*dia_slope+episode*.55+rng.normal(0,4),45,150)))
            d=min(d,s-10)
            p=int(round(np.clip(pulse_base+rng.normal(0,7),45,145)))
            reading.append(Reading(s,d,p,origin+timedelta(days=day)))
        # Train on history preceding the target reading; split by patient ID.
        for day in range(5,15):
            window=reading[day-5:day]
            next_reading=reading[day]
            xs.append(features(window))
            ys.append(int(next_reading.systolic>=140 or next_reading.diastolic>=90))
            groups.append(patient)
            baseline.append(int(window[-1].systolic>=140 or window[-1].diastolic>=90))
    return np.array(xs),np.array(ys),np.array(groups),np.array(baseline)


def metrics(labels,predictions,probs):
    return {'n':int(len(labels)), 'accuracy':round(float(accuracy_score(labels,predictions)),4),
        'precision':round(float(precision_score(labels,predictions,zero_division=0)),4),
        'recall':round(float(recall_score(labels,predictions,zero_division=0)),4),
        'f1':round(float(f1_score(labels,predictions,zero_division=0)),4),
        'roc_auc':round(float(roc_auc_score(labels,probs)),4),
        'brier':round(float(brier_score_loss(labels,probs)),4),
        'confusion_matrix_tn_fp_fn_tp':confusion_matrix(labels,predictions,labels=[0,1]).ravel().astype(int).tolist()}


def train(seed:int=699):
    x,y,groups,baseline=synthetic_patient_dataset(seed=seed)
    splitter=GroupShuffleSplit(test_size=.20,n_splits=1,random_state=seed)
    tr,te=next(splitter.split(x,y,groups))
    assert len(set(groups[tr]) & set(groups[te]))==0, 'patient leakage detected'
    clf=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1500,random_state=seed))
    clf.fit(x[tr],y[tr])
    probabilities=clf.predict_proba(x[te])[:,1]
    predictions=(probabilities>=.5).astype(int)
    result=metrics(y[te],predictions,probabilities)
    benchmark=metrics(y[te],baseline[te],baseline[te]*.98+.01)
    majority=int(np.mean(y[tr])>=.5)
    major_acc=float(accuracy_score(y[te],np.full(len(te),majority)))
    # Cluster bootstrap: resample held-out patients, NOT individual windows.
    rng=np.random.default_rng(2718)
    held_out_groups=np.unique(groups[te]); by_group={g:np.flatnonzero(groups[te]==g) for g in held_out_groups}
    acc=[]
    for _ in range(400):
        sampled=rng.choice(held_out_groups,len(held_out_groups),replace=True)
        idx=np.concatenate([by_group[g] for g in sampled])
        acc.append(float(accuracy_score(y[te][idx],predictions[idx])))
    scaler=clf.named_steps['standardscaler']; logreg=clf.named_steps['logisticregression']
    artifact={'model_version':'synthetic-next-reading-1.0.0','feature_names':FEATURE_NAMES,
        'mean':scaler.mean_.tolist(),'scale':scaler.scale_.tolist(),
        'coefficients':logreg.coef_[0].tolist(),'intercept':float(logreg.intercept_[0]),
        'training_purpose':'Demo-only prediction of next reading above illustrative 140/90 band',
        'data_origin':'Deterministically generated synthetic trajectories; not medical records',
        'training_seed':seed,'n_training_patients':int(len(np.unique(groups[tr])))}
    ROOT.joinpath('artifacts').mkdir(parents=True,exist_ok=True)
    ROOT.joinpath('artifacts/risk_model_v1.json').write_text(json.dumps(artifact,indent=2),encoding='utf8')
    report={'seed':seed,'task':'binary next-reading elevation classification (>=140 systolic OR >=90 diastolic)',
        'data_source':'Synthetic BP/pulse readings generated by scripts/train_risk_model.py',
        'patient_count':int(len(np.unique(groups))), 'total_windows':int(len(y)),
        'train_patients':int(len(np.unique(groups[tr]))),'test_patients':int(len(held_out_groups)),
        'training_windows':int(len(tr)),'test_windows':int(len(te)),
        'test_positive_fraction':round(float(np.mean(y[te])),4),
        'test_metrics':result,'last_observation_benchmark':benchmark,
        'majority_class_benchmark_accuracy':round(major_acc,4),
        'accuracy_cluster_bootstrap_95pct_interval':[round(float(v),4) for v in np.quantile(acc,[.025,.975])],
        'evaluation_note':'Held-out split is grouped by synthetic patient; repeated windows from a patient never cross partitions.',
        'limits':'Synthetic data only; no external validation, no causal interpretation, not clinically reliable.'}
    ROOT.joinpath('artifacts/validation_metrics.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(json.dumps(report,indent=2))
    return report

if __name__=='__main__':
    train()
