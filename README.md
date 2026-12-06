# HealthTrack

Shawn Miller | MSCS-699-B01 | University of the Cumberlands  
Instructor: Michael Solomon | December 2026

HealthTrack is a prototype for outpatient hypertension monitoring. It uses FastAPI, SQLAlchemy, SQLite and Alembic for the backend, with a Dash and Plotly dashboard. The system tracks vital signs and activity, generates risk assessments and CSV reports, manages alerts and displays live updates.

## Run locally

Install Python 3.11 or newer. Open PowerShell in the project folder and run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\deployment\setup.ps1
# Run the next two commands only for a new fictional database:
.\.venv\Scripts\python.exe -m scripts.seed_demo
.\.venv\Scripts\python.exe -m scripts.seed_dashboard
.\deployment\run.ps1
```

Open http://127.0.0.1:8000/dashboard/ for the dashboard or http://127.0.0.1:8000/docs for the API documentation. Run setup and startup in the same PowerShell session.

The demo accounts are `demo_admin`, `demo_patient`, `demo_nurse` and `demo_clinician`. The password format is `Demo-<role>-ChangeMe!`. These accounts are for testing with fictional data only.

## Testing

The final Windows test run passed all 66 tests in 49.49 seconds, with three dependency warnings. All four database migrations and the dashboard smoke checks passed. The integrated build also passed [GitHub Actions validation](https://github.com/S-Miller-1/HealthTrack-Repository/actions/runs/47663227117).

Manual browser checks covered charts, risk exports, alert transitions and restart persistence before the performance merge. A follow-up logout check passed on the integrated build. See the [final testing results](docs/Final_Testing_Results.md) for details.

To run validation again, use `deployment/validate.ps1` in a separate PowerShell session after setup.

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

- [Final technical report (PDF)](docs/Final%20Technical%20Report.pdf)
- [Risk model validation (PDF)](docs/Risk%20Model%20Validation.pdf)
- [Risk system integration guide (PDF)](docs/Risk%20System%20Integration%20Guide.pdf)
- [Risk testing results (Word)](docs/Shawn_Miller_Risk_Testing_Results.docx)
- [Deployment guide](docs/Final_Deployment_Guide.md)
- [Maintenance guide](docs/Final_Maintenance_Guide.md)
- [Handover guide](docs/Final_Handover_Guide.md)
- [Testing results](docs/Final_Testing_Results.md)
- [Performance report](docs/Final_Performance_Report.md)
- [Submission guide](GITHUB_AND_COURSE_SUBMISSION.md)

## Limitations

HealthTrack is intended for educational use with fictional data. The risk model and alert thresholds have not been clinically validated. Use with real patients would require stronger identity management, encryption, retention controls, security review and clinical validation. The prototype does not support validated medical devices or external notifications.

Older API snapshots and phase documents are included for reference. Swagger displays the current API routes.
