# Risk Assessment System — Testing Scenarios and Results
**Shawn Miller | MSCS-699-B01 | November 22, 2026**

## Verified tests (standalone engine and trained synthetic predictor)
Test command: `python -m pytest -q tests/test_risk_assessment.py -k 'not endpoints and not consent'`  
Execution environment: add-on files in the development container; Python 3 and pytest.

| Test case | Input or action | Expected behavior | Observed result |
|---|---|---|---|
| T01 No vital data | Assess `[]` | Insufficient data, not low risk | **PASS** |
| T02 Explainable scoring | Five 148/94 readings plus activity | Contributions sum to score; repeated elevation shown | **PASS** |
| T03 Extreme sample | 185/121 | Critical rule classification | **PASS** |
| T04 Trend | Nine chronologically increasing readings | Ordered history and trend label | **PASS** |
| T05 Predictive repeatability | Same 5 readings + fixed model JSON | Identical, bounded 0–1 output | **PASS** |
| T06 Prediction sample minimum | One reading | Validation error for missing history | **PASS** |
| T07 100-point score cap | Multiple extreme/high factors | Visible cap adjustment reconciles contributions to 100 | **PASS** |

**Result: 7 passed, 0 failed, 2 integration-focused cases deselected (not run).** The code for the additional end-to-end cases is included, but requires installing this extension into the actual Phase 3 repository and running its authenticated test fixtures. Do not report those cases as passed until run.

**Additional adapter harness check:** 9 tests passed using a locally reconstructed, simplified database/auth/API adapter that mimics relevant HealthTrack table and permission shapes. This is useful integration smoke-test evidence but is **not** a substitute for running the actual repository test suite.

## Additional packaging checks (not real-repository integration)
- Re-ran 7 standalone tests: **7 passed, 2 integration-focused tests deselected**.
- Re-ran the simplified API/database adapter harness: **9 passed, 4 development-key warnings**. Those warnings were caused by a deliberately short test-only HMAC key; use a 32+-byte key in actual setup.
- Re-ran seeded synthetic training: the two JSON artifacts produced identical SHA-256 hashes to the packaged versions, confirming deterministic regeneration in this environment.
- Ran the add-on installer twice on a representative file-layout fixture: new Word documents and sample reports copied, syntax parsed, and README/router insertion occurred only once. This is **installer smoke testing only**, not evidence that the original HealthTrack checkout passed.

## Synthetic model holdout validation
The training script `python -m scripts.train_risk_model` completed with a group-held-out 1,300-window evaluation. Accuracy **81.15%**, F1 **82.39%**, ROC-AUC **0.8943**, Brier score **0.1307**; last-value benchmark accuracy **80.38%**. This is a synthetic-only result, not a clinical-performance claim. Details and false-positive/false-negative counts appear in `artifacts/validation_metrics.json`.

## Integration scenarios to run in the real checkout
| Case | Procedure | Acceptance criteria | Status |
|---|---|---|---|
| I01 Risk creation | Patient adds 5 fictional readings; POST `/patients/1/risks/assess` | 201 plus source ID, factors, score, trend, predictor | Pending real-repo run |
| I02 Role security | Assigned nurse reads; unrelated patient/admin tries | 200 for assigned nurse; 403 for non-chart roles | Pending real-repo run |
| I03 Consent | Admin turns monitoring consent off | Assessment and reporting endpoints reject with 403 | Pending real-repo run |
| I04 CSV reporting | Authenticated owner requests `/report.csv` | Valid downloadable CSV; no-store header | Pending real-repo run |
| I05 History | Multiple readings/assessments | Past versions displayed newest first | Pending real-repo run |
| I06 Dashboard | Select authorized patient in Dash | Chart and explanation panel update; download works | Manual browser test pending |
| I07 Migrations | Run `alembic upgrade head` and `alembic current` | Risk table exists and revision recorded | Pending real-repo run |
| I08 Backward compatibility | Run complete existing pytest suite | Existing tests still pass | Pending real-repo run |

## Safety and quality notes
Use fabricated patients only. The feature branch containing the separate alert system has a different migration head; reconcile migration lineage before merging both features. The dashboard and backend enforce the existing HealthTrack patient-ownership/staff-assignment checks. Reports explicitly label suggestions as system-generated. Rule thresholds are instructional, **not a clinical triage protocol**. Test failures and warnings should be preserved in a dated local run log before submission.
