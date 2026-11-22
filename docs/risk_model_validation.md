# Model Validation (1–2 page report content)
**Shawn Miller | Computer Science Capstone (MSCS-699-B01) | Instructor: Michael Solomon**  
**Project:** HealthTrack Risk Assessment System | **Date:** November 22, 2026

## Purpose and model selection
HealthTrack uses two separate methods. The first is a transparent, deterministic rule score that rates the latest blood pressure, pulse, recent repeated elevation, pressure change, and (when present) recorded daily activity. Individual contributions are shown beside the resulting 0–100 score and level (low, moderate, high, critical). The point weights and thresholds are **illustrative engineering rules, not validated clinical criteria**. Extreme sample values trigger a demonstration critical flag. When no reading exists, the result is *insufficient data* rather than *low risk*.

The second method uses supervised logistic regression to estimate whether the **next recorded blood-pressure reading** will exceed an illustrative measurement band (systolic ≥140 mmHg or diastolic ≥90 mmHg). Logistic regression was selected because it is reproducible, compact, easy to test, and interpretable relative to a more opaque model. The predictor is distinct from the rule score; its numeric output must not be interpreted as a medically validated probability of disease or future harm.

## Data and feature engineering
No clinical training data was available. A deterministic simulator generated **650 fictional patient trajectories** with changing baseline pressure, pulse variation, measurement noise, and temporary elevated episodes. This produced **6,500 labeled five-reading windows** (10 windows per synthetic patient). For each prediction, the input included only the **preceding five measurements**; the label came from the following measurement. Ten features were used: mean systolic/diastolic/pulse; last systolic/diastolic; pressure slopes; maximum systolic/diastolic; and recent count of measurements beyond the demonstration band. Feature scaling was fitted only to training data. No demographic fields, personal identifiers, or patient records were included.

## Testing and measured results
A seeded **patient-grouped 80/20 split** assigned all windows belonging to each fictional patient to only one partition: **520 patients and 5,200 windows for training; 130 patients and 1,300 windows for testing**. The untouched held-out group evaluated generalization to different synthetic patients, rather than letting repeat windows for the same patient leak into training.

| Test measure (held-out synthetic group) | Result |
|---|---:|
| Accuracy | **81.15%** |
| Precision | **82.21%** |
| Recall (sensitivity for the synthetic target) | **82.56%** |
| F1 score | **82.39%** |
| ROC-AUC | **0.8943** |
| Brier score (lower is better) | **0.1307** |
| Confusion matrix | TN 482, FP 124, FN 121, TP 573 |
| Last-observation benchmark accuracy | 80.38% |
| Majority-class benchmark accuracy | 53.38% |
| Group-bootstrap 95% interval for accuracy | 78.07%–84.31% |

The model exceeded the last-observation benchmark by **0.77 percentage points** on these generated cases and exceeded the simple majority baseline by 27.77 points. This improvement over the stronger benchmark is small and was **not established as statistically significant**. The group-bootstrap interval illustrates uncertainty arising from which simulated patients appear in the test set.

## Reliability, limitations, and next steps
The rule system is deterministic and auditable; tests cover band assignment, extreme values, missing data, trend ordering, contribution accounting, and repeatable prediction. The model artifact is a versioned JSON file with the scaler parameters and coefficients, avoiding untrusted pickle loading. Results include the model version and an explicit synthetic-only warning. Real clinical accuracy, calibration, fairness, subgroup performance, longitudinal external validity, and effects on outcomes **have not been established**. Simulation assumptions may be easier than real-life measurements, and the 0.8115 accuracy must never be presented as accuracy in patients. Before any real deployment, obtain appropriately governed longitudinal clinical data, define expert-approved outcomes and thresholds, conduct external and prospective evaluation, recalibrate, review subgroup performance and safety, and complete privacy/security review with clinical oversight. This build is a local educational demonstration using fictional data only.
