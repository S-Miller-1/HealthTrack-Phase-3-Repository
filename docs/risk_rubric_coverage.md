# Risk requirement coverage

| Requirement | Implementation |
|---|---|
| Metric scores, abnormal patterns, levels and explanations | app/risk_engine.py |
| Historical prediction | app/risk_ml.py, scripts/train_risk_model.py, artifacts/ |
| Saved factors, trends and suggestions | app/risk_service.py, app/risk_models.py |
| API, charts and CSV/JSON reports | app/risk_router.py, dashboard/risk_callbacks.py |
| Model evaluation | risk_model_validation.md |
| Testing | risk_testing.md, tests/test_risk_assessment.py |
| Reports and integration | risk_report_template.md, risk_integration.md, reports/ |

The integrated implementation passed the final regression. Manual risk reporting and CSV exports were verified. Synthetic validation does not establish clinical reliability. See Final_Testing_Results.md for final evidence.
