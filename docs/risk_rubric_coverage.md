# Risk Assessment System — Requirement and Rubric Crosswalk

**Shawn Miller · MSCS-699-B01**

| Assignment requirement | Implementation / evidence | Status |
| --- | --- | --- |
| Individual metric health scores | `app/risk_engine.py::score_reading` scores systolic, diastolic, pulse, and optionally recent activity with visible point values | Built / standalone tested |
| Abnormal pattern identification | Repeated elevated samples, rising systolic series and extreme-value flags in `app/risk_engine.py` | Built / standalone tested |
| Predictive model with historical data | Five-reading logistic-regression model in `app/risk_ml.py`, seeded training in `scripts/train_risk_model.py`; artifacts under `artifacts/` | Built / synthetic validation |
| Risk trend analysis | 30-reading trend in `assessment`, persisted assessments in `app/risk_service.py`, `risk_assessments` table | Built / end-to-end pending |
| Risk classifications and colors | Low, moderate, high, critical, and insufficient data plus accessible text and colors in `app/risk_engine.py` | Built / standalone tested |
| Factors and specific contributions | `factors` include metric names, observed values, explanations and numerical impact | Built / standalone tested |
| Automatic suggestions clearly labeled | `recommendations` use `System-generated` prefixes; educational-only warnings appear in API and dashboard | Built / standalone tested |
| Historical scores and influencing factors | SQLAlchemy snapshots and `/patients/{id}/risks` / `latest` / `report` APIs | Built / real-repository run pending |
| Visualization and downloads | Dash risk panel with Plotly history, CSV dashboard/API download, JSON report; sample reports in `reports/` | Built / browser check pending |
| Risk assessment implementation | `app/risk_*.py`, migration, API and dashboard integration script | Delivered / install pending |
| Model validation documentation (1–2 pages) | `docs/Shawn_Miller_Risk_Model_Validation.docx` (2 report pages + separate cover), plus graph and metrics | Delivered |
| Testing scenarios and results | `tests/test_risk_assessment.py`, `docs/Shawn_Miller_Risk_Testing_Results.docx`, `docs/risk_testing.md` | Delivered / complete integration run pending |
| Risk reporting templates | `docs/Shawn_Miller_Risk_Report_Template.docx`, examples in `reports/` | Delivered |
| System integration guide | `docs/Shawn_Miller_Risk_Integration_Guide.docx`, `docs/risk_integration.md`, `GITHUB_AND_COURSE_SUBMISSION.md` | Delivered |
| Model accuracy and reliability (30%) | Holdout split by synthetic patient; accuracy/F1/ROC-AUC/Brier score, two baselines and bootstrap interval | Synthetic validation complete; clinical reliability unknown |
| Implementation quality (25%) | Modular code, JWT authorization and consent checks, explainable API, dashboard | Integrated review pending |
| Documentation completeness (20%) | Four Word deliverables, four supporting Markdown docs, sample outputs, crosswalk | Delivered |
| Integration effectiveness (15%) | Existing HealthTrack database, authentication, dashboard and Alembic wiring | Installer created; real project smoke-test pending |
| Code organization (10%) | Layered engine, ML inference, service, models, router, tests and scripts | Delivered |

**Scope and safety:** This is a classroom prototype using fictional data. No real medical data, clinical validation, or HIPAA-compliant deployment is claimed.
