# Risk Assessment System — Testing Scenarios and Results

**Shawn Miller | MSCS-699-B01 | November 22, 2026**  
**Tested checkout:** `D:\Shawn\HealthTrack-Phase-3-Repository` (Windows PowerShell, Python 3.12.10, pytest 9.2.0).

## Verified in the real HealthTrack checkout

| Test or feature | Evidence | Result |
|---|---|---|
| Risk assessment automated tests | `python -m pytest tests\test_risk_assessment.py -v` | **9 passed, 0 failed**, 2 warnings |
| Entire regression suite | `python -m pytest -v` | **53 passed, 0 failed**, 3 warnings |
| Original application coverage | 22 API, 8 dashboard monitor, 3 dashboard socket and 11 model tests | **44 passed** |
| Database upgrade | Alembic migration completed after migration fix; `alembic current` showed `0004_risk_assessments (head)` | **PASS** |
| Dashboard | Browser screenshot provided: saved **Moderate 45/100** score, factor details, advice, forecast, and chart | **PASS** |
| CSV report download | First downloaded CSV: one assessment (ID 1), score 45, moderate | **PASS** |
| Saved report history | Second CSV: two assessments (IDs 1 and 2) with distinct timestamps | **PASS** |

The test warnings were **non-failing dependency deprecations** (Dash pytest plugin, Starlette/httpx test client, and WSGI middleware). They do not change the 53/53 result.

### What the dashboard actually showed

- Contributing factors: **systolic band +25** and **diastolic band +20**.
- Trend based on readings: **decreasing**.
- Synthetic forecast: **82.6%** (marked NOT CLINICALLY VALIDATED).
- System-generated suggestion: review the trend and confirm measurements during the next care-team check-in.
- The single provided dashboard screenshot shows one plotted assessment. The **second CSV independently confirms** two saved history entries. An updated browser screenshot showing both chart points has not been supplied.
- Both saved scores were 45/100 because the same underlying readings were used twice.

The two exported CSV records appear in `evidence/risk_history_verified_2026-11-22.csv` and contain **fictional demonstration records**.

## Automated scenario coverage

The nine tests in `tests/test_risk_assessment.py` cover: missing readings; explainable factor contributions and labels; extreme-reading severity; a 100-point cap; chronological trends; deterministic bounded synthetic predictions; minimum history requirements; authorized risk API assessment/history/CSV exports; and denial when monitoring consent is withdrawn. Those tests passed in the actual project, not just the earlier simplified development harness.

## Synthetic model validation (separate from end-to-end tests)

A held-out evaluation on synthetic patient histories reported **81.15% accuracy**, **82.39% F1**, **0.8943 ROC-AUC**, **0.1307 Brier score**, compared with **80.38%** accuracy for the previous-reading benchmark. See `artifacts/validation_metrics.json` and `docs/risk_model_validation.md` for details. This is a classroom demonstration, **not clinical validation**.

## Submission evidence and remaining limitations

A refreshed Word testing report includes the user-supplied dashboard screenshot and a verification table for both downloaded CSVs. Retain the **original exported CSV files** and **original dashboard screenshot** in the course submission evidence archive; a typed summary of console output should not be described as an original terminal screenshot. A terminal screenshot may be captured locally for additional evidence.

Do not use real patient data. Formal clinical validation, deployment security/HIPAA review, production monitoring, and combined testing with the separate alert-feature branch are not part of these verified results.
