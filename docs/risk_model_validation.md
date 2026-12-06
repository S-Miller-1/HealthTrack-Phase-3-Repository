# Risk model validation

Shawn Miller | MSCS-699-B01 | November 22, 2026

HealthTrack uses an explainable 0–100 rule score and a separate logistic regression forecast of the next fictional reading crossing 140 systolic or 90 diastolic. Missing data is not low risk.

The simulator produced 6,500 five-reading windows from 650 fictional patients. Ten features describe pressure, pulse, slopes, maxima and recent elevations. An 80/20 patient-grouped split kept patients separate: 520 training and 130 test patients. Scaling was fitted on training data only.

| Held-out metric | Result |
|---|---:|
| Accuracy | 81.15% |
| Precision | 82.21% |
| Recall | 82.56% |
| F1 | 82.39% |
| ROC-AUC | 0.8943 |
| Brier score | 0.1307 |
| Confusion matrix | TN 482, FP 124, FN 121, TP 573 |
| Last-reading baseline | 80.38% |
| Majority baseline | 53.38% |
| 95% grouped bootstrap accuracy interval | 78.07–84.31% |

The model beat the last-reading baseline by 0.77 percentage points; statistical significance was not established. The versioned JSON artifact avoids pickle loading. Clinical accuracy, calibration, fairness and external validity remain unknown. Real deployment requires governed clinical data, prospective validation and independent review.
