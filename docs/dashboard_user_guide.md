# Dashboard user guide

Follow [deployment instructions](Final_Deployment_Guide.md) and open http://127.0.0.1:8000/dashboard/.

1. Sign in as demo_nurse, demo_clinician or demo_patient using the README credentials.
2. Select an authorized patient. Review vital cards, activity and charts.
3. Use Generate Assessment or Download Risk CSV. Assigned staff can manage alerts.
4. Check connection status. WebSocket updates have a polling fallback.
5. Sign out when finished.

Add fictional readings in Swagger (/docs) using the vitals or activities endpoints. If no patient appears, check enrollment, assignment and consent. If charts are missing, seed fictional dashboard data or add readings. Renew expired sessions and confirm dashboard.run:app is running.

Alert colors and risk scores are educational examples, not medical advice.
