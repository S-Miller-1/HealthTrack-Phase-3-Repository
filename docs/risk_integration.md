# Risk integration

The risk system shares the existing database, JWT authorization, assignments and consent checks. risk_engine.py scores readings; risk_ml.py loads the JSON model; risk_service.py handles snapshots; risk_models.py defines storage; risk_router.py exposes routes. dashboard/risk_callbacks.py provides charts and CSV downloads.

Follow [deployment instructions](Final_Deployment_Guide.md). Risk migration 0004 is already integrated; no separate installer is needed.

| Method | Route |
|---|---|
| POST | /patients/{id}/risks/assess |
| GET | /patients/{id}/risks |
| GET | /patients/{id}/risks/latest |
| GET | /patients/{id}/risks/report |
| GET | /patients/{id}/risks/report.csv |

Select a fictional patient in the dashboard to generate an assessment or download history. Five readings are required for a forecast; no readings return insufficient_data.

For missing assessments, generate one. For 403, check role, assignment and consent. For missing tables, check DATABASE_URL and migrations. For missing forecasts, check readings and artifacts/risk_model_v1.json.

Retrain only when replacing the model: install requirements-training.txt and run python -m scripts.train_risk_model. Record version and metrics; do not overwrite historical scores. Clinical validity is unverified.
