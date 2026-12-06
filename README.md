# HealthTrack

Shawn Miller | MSCS-699-B01 | University of the Cumberlands  
Instructor: Michael Solomon | December 2026

HealthTrack is a local prototype for outpatient hypertension monitoring. It combines FastAPI, SQLAlchemy, SQLite, Alembic and a Dash/Plotly dashboard. It supports vital and activity tracking, risk assessments, CSV reports, persistent alerts and real-time updates.

## Run locally

Use Python 3.11 or newer. From the project folder in PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\deployment\setup.ps1
# Run the next two commands only for a new fictional database:
.\.venv\Scripts\python.exe -m scripts.seed_demo
.\.venv\Scripts\python.exe -m scripts.seed_dashboard
.\deployment\run.ps1
```

Open http://127.0.0.1:8000/dashboard/ for the dashboard or http://127.0.0.1:8000/docs for Swagger. Use the same shell for setup and startup.

Demo accounts: `demo_admin`, `demo_patient`, `demo_nurse`, `demo_clinician`. Password format: `Demo-<role>-ChangeMe!`. These are fictional training accounts only.

## Testing

Run `deployment/validate.ps1` in a separate PowerShell session. The final Windows run passed all 66 tests in 49.49 seconds with three dependency warnings. Four migrations and dashboard smoke checks passed. The final implementation also passed GitHub Actions. Manual checks covered charts, risk exports, alert transitions, logout and restart persistence.

## Project files

- `app/`: API, database models, authentication, risk and alerts
- `dashboard/`: charts, callbacks and WebSocket updates
- `alembic/`: database migrations
- `tests/`: automated tests
- `deployment/`: setup, startup and validation scripts
- `docs/`: reports and guides
- `evidence/`: screenshots and test evidence
- `scripts/`: demo data, model training and benchmarks

## Final documents

- [Technical report](docs/Shawn_Miller_HealthTrack_Final_Technical_Report.pdf)
- [Deployment guide](docs/Final_Deployment_Guide.md)
- [Maintenance guide](docs/Final_Maintenance_Guide.md)
- [Handover guide](docs/Final_Handover_Guide.md)
- [Testing results](docs/Final_Testing_Results.md)
- [Performance report](docs/Final_Performance_Report.md)
- [Submission guide](GITHUB_AND_COURSE_SUBMISSION.md)

## Limits

Use fictional data only. The risk model and alert thresholds are not clinically validated. Real patient use would require stronger identity management, encryption, retention controls, security review and clinical validation. The prototype does not support validated medical devices or external notifications. Older API snapshots and phase documents are retained for reference; Swagger shows the current routes.
