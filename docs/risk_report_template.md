# HealthTrack — Risk Assessment Reporting Template
**Report status:** EDUCATIONAL DEMONSTRATION ONLY — NOT FOR CLINICAL USE  
**Patient:** [Fictional display name] | **Patient ID:** [ID] | **Report generated:** [UTC timestamp]  
**Assessment ID:** [ID] | **Rule version:** [rules-1.0.0] | **Predictor version:** [synthetic-next-reading-1.0.0]

## Latest evaluation
| Item | Example / field |
|---|---|
| Risk score | [0–100] |
| Classification | [Low / Moderate / High / Critical / Insufficient Data] |
| Color/accessible label | [Green / Amber / Orange / Red / Gray; never color alone] |
| Latest blood pressure | [SYS / DIA mmHg] |
| Latest pulse | [BPM] |
| Change since previous assessments | [Increasing / Decreasing / Stable / Insufficient History] |
| Synthetic next-reading estimate | [Number with synthetic-only warning or Unavailable] |

## Contributing factors
| Metric/value | Reason shown to reviewer | Score contribution |
|---|---|---:|
| [Systolic value] | [Demonstration scoring band] | [+ points] |
| [Diastolic value] | [Demonstration scoring band] | [+ points] |
| [Pulse value] | [Demonstration scoring band] | [+ points] |
| [Recent repeated measurements] | [Pattern] | [+ points] |
| [Recorded activity, if present] | [Data-quality-qualified factor] | [+ points] |

## Historical trend
[Embed saved risk-score line chart or attach authenticated CSV/JSON trend report. Scores correspond to the rule version active at the assessment date.]

## System-generated suggestions — human review required
[Show rule-triggered, non-prescriptive action prompts with a clear "System-generated" prefix. These are not diagnoses, prescriptions or emergency triage instructions.]

**Reviewer:** [Authorized clinician] | **Review date:** [Date] | **Disposition / notes:** [Review comments]  
**Warnings:** Synthetic model performance is not clinical validation. Do not use this software to make care decisions or to evaluate real patients.
