# HealthTrack Risk Assessment — System Integration Guide
**Shawn Miller | Computer Science Capstone (MSCS-699-B01)**

## 1. Architecture and integration points
The extension builds on the existing public `S-Miller-1/HealthTrack-Phase-3-Repository` **main** branch. It reuses its FastAPI application, SQLAlchemy `Patient`, `VitalSigns` and `ActivityData` tables, signed JWT roles, assigned-care-team authorization and monitoring consent rules. `app/risk_engine.py` contains independent and testable scoring logic; `app/risk_ml.py` loads a JSON model; `app/risk_service.py` maps database records to the engine; `app/risk_models.py` stores append-only snapshots; and `app/risk_router.py` exposes REST endpoints. `dashboard/risk_callbacks.py` adds patient-scoped visualization and CSV downloads to the existing Dash UI. The original records remain the source of truth.

## 2. Windows/PowerShell installation
First copy or clone the existing HealthTrack repository to a **new working folder** and back it up. Unzip `HealthTrack_Risk_System.zip` into a separate folder. In a PowerShell terminal from the unzipped add-on directory:

```powershell
py scripts\install_risk_extension.py "C:\Projects\Shawn\HealthTrack_Phase3_Fresh"
cd "C:\Projects\Shawn\HealthTrack_Phase3_Fresh"
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m alembic current
python -m alembic upgrade head
python -m pytest tests\test_risk_assessment.py -v
python -m pytest -q
python -m uvicorn dashboard.run:app --reload
```

Use the actual local repository path if different. The installer adds one router to `app/main.py`, registers new model metadata for Alembic, optionally inserts an assessment hook after each new vital, and adds a risk dashboard section without overwriting existing records. It also copies the four Word deliverables, model evaluation data, testing materials, and sample reports to the existing project using their corresponding relative paths. It **does not** execute migrations, touch the real SQLite file, or push to GitHub. Re-running with the same add-on files is idempotent. For manual-only scoring, use `--manual-assess-only` with the installer. If the alert-system migration from an unmerged feature branch is present, the installer deliberately stops so its lineage can be reconciled first.

**After updating model code**, re-train with `python -m scripts.train_risk_model` only if intentionally changing the demonstration model. Record the generated metrics for any replacement version. Training dependencies (`numpy`, `scikit-learn`) are required only to re-train, not for rule scoring or inference; install them separately if needed.

## 3. API and example workflow
Sign in at `POST /auth/token` using the existing fictional accounts. Swagger at `http://127.0.0.1:8000/docs` allows a user to authorize once. For a patient who is enrolled and has active monitoring consent:

| Method | Path | Purpose |
|---|---|---|
| POST | `/patients/{id}/risks/assess` | Generate and store a snapshot |
| GET | `/patients/{id}/risks` | List historical scoring snapshots |
| GET | `/patients/{id}/risks/latest` | Return latest snapshot and explanations |
| GET | `/patients/{id}/risks/report` | Report with factors, recommendation and history |
| GET | `/patients/{id}/risks/report.csv` | Download all stored assessment rows |

All routes require valid JWT chart authorization and active consent. An admin manages enrollment but is **not** automatically allowed to view clinical charts. The default installer additionally saves a score after a new vital is entered; users can still explicitly create one through POST `/assess`. At least five recent readings are required for the ML forecast; fewer still receive an explainable rule score. Missing readings result in `insufficient_data` rather than a false-safe classification.

## 4. Dashboard and report usage
Start `python -m uvicorn dashboard.run:app --reload`, visit `http://127.0.0.1:8000/dashboard/`, sign in as a demo patient or assigned clinician/nurse and select a fictional patient. The Risk Assessment panel displays the latest numeric score, label, factor-level point contributions, synthetic forecast when available, guidance disclaimer, and a historical line chart. **Generate Assessment** appends another snapshot. **Download Risk CSV** creates a local export. The API's JSON report remains available through Swagger. All charts are filtered to an authorized patient.

## 5. Operations, assumptions, and safeguards
This is a **classroom prototype**, not a deployable clinical decision-support system. Snapshot history is append-only at the application level; demonstration hard deletes in the existing backend can still affect referential history. Production use would require clinical approval, stronger auditing and tamper protection, immutable corrections, key management, encryption, MFA/OIDC, data minimization, backup controls, retained-record policy, access logging and HIPAA security review. Backfill historical scores only with a documented script and version; do not silently re-score old readings using updated rules and overwrite history. Withholding consent blocks report access; whether legally retained results must be preserved or deleted requires a formal privacy/retention policy.

### Troubleshooting
- `404 No stored risk assessments`: POST the assessment endpoint once (or add demo vitals after the installer is applied).
- `403` access error: confirm token role, assignment, enrollment and consent; do not disable authorization to "fix" it.
- `No such table: risk_assessments`: run migrations against the same `DATABASE_URL` as the running API.
- Alembic "multiple heads": your alert-feature branch may be present; reconcile migration ancestry, do not blindly delete or stamp revisions.
- Prediction unavailable: add five valid readings and check `artifacts/risk_model_v1.json` and its feature schema.
