# START HERE — GitHub and MSCS-699 Submission Guide

**Student:** Shawn Miller  
**Course:** Computer Science Capstone (MSCS-699-B01)  
**Assignment:** Risk Assessment System  
**Instructor:** Michael Solomon  
**Project:** HealthTrack (fictional data only)

## Which files go where?

**GitHub — add the implemented extension to the existing project repository**  
Repository: `https://github.com/S-Miller-1/HealthTrack-Phase-3-Repository`  
The extension belongs **inside that existing project**, with its exact `app/`, `dashboard/`, `alembic/`, `artifacts/`, `tests/`, `scripts/`, `reports/` and `docs/` paths maintained. **Do not create a separate repository with only the extension and claim it integrates with HealthTrack. Do not upload the ZIP as the source code.** Use the installer so the extension is connected to the current app and dashboard.

**Course assignment upload — attach these five deliverables or a single ZIP containing them:**

| Required deliverable | File or folder to submit |
| --- | --- |
| Risk assessment implementation | GitHub repository link + integrated `app/risk_*.py`, `dashboard/risk_callbacks.py`, `artifacts/`, and migration |
| Model validation, 1–2 pages | `docs/Shawn_Miller_Risk_Model_Validation.docx` (two report pages + separate title page) |
| Testing scenarios/results | `docs/Shawn_Miller_Risk_Testing_Results.docx` (update the pending integration results after testing) |
| Risk reporting templates | `docs/Shawn_Miller_Risk_Report_Template.docx` + `reports/sample_risk_report.html`, `.json`, trend image and history CSV |
| System integration guide | `docs/Shawn_Miller_Risk_Integration_Guide.docx` |

Also include the GitHub URL in the LMS submission comment and a short screenshot of the working risk panel, `/docs` risk endpoints, and completed pytest output **once actually run**. If the course accepts only one attachment, submit a ZIP containing the four Word documents, evidence screenshots, examples, and a text file with the GitHub repository URL. If the instructor explicitly asks for source files, attach the full integrated code ZIP as well.

## Install to existing HealthTrack repository (Windows PowerShell)

**1. Back up your existing project and work on a new feature branch.** In the existing HealthTrack folder:

```powershell
cd "C:\Projects\Shawn\HealthTrack_Phase3_Fresh"
git status
git switch main
git pull origin main
git switch -c feature/risk-assessment-system
```

If `git status` shows uncommitted work, preserve it before switching branches. The extension targets the repository's **main** branch. The separate `feature/healthtrack-alert-system` branch uses a competing database migration. Do not mix these branches without reconciling Alembic revisions.

**2. Extract the add-on ZIP separately, then run its installer** from the folder containing `GITHUB_AND_COURSE_SUBMISSION.md`:

```powershell
py scripts\install_risk_extension.py "C:\Projects\Shawn\HealthTrack_Phase3_Fresh"
```

The script copies all new risk code, model artifacts, tests, Word documentation and fictional sample reports, and patches `app/main.py`, `alembic/env.py`, `dashboard/ui.py`, `dashboard/assets/style.css`, and `README.md`. It **does not** write to a patient database, run migrations or push to GitHub. It refuses to overwrite different files with the same paths.

**3. Install, migrate and verify**, inside the HealthTrack folder:

```powershell
cd "C:\Projects\Shawn\HealthTrack_Phase3_Fresh"
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m alembic heads
python -m alembic upgrade head
python -m pytest tests\test_risk_assessment.py -v
python -m pytest -q
python -m uvicorn dashboard.run:app --reload
```

Check the Risk Assessment panel at `http://127.0.0.1:8000/dashboard/` and the `Risk assessments` endpoints at `http://127.0.0.1:8000/docs`. Use fictional seeded patients and demo credentials **only on localhost**. Generate sample assessments, verify history, factors, color-coded labels, suggestions and CSV downloads. Capture screenshots of the dashboard, Swagger endpoints and tests. If any check fails, fix it before telling the instructor it passed.

**4. Commit and push the integrated project** after checks pass:

```powershell
git status
git add app dashboard alembic scripts artifacts tests docs reports requirements-training.txt README.md
git diff --cached --stat
git commit -m "Add explainable health risk assessment, validation, and reporting"
git push -u origin feature/risk-assessment-system
```

Open a pull request from `feature/risk-assessment-system` into `main`. Merge only after checking tests and database migrations. If you need to include both risk assessment and the earlier alert feature, reconcile migration history **before** merging.

**Do not commit:** `healthtrack.db`, `.env`, secrets, `__pycache__`, `.venv`, real patient data, screenshots displaying real patient information, or local training caches. The existing `.gitignore` protects many of these; double-check `git status` anyway.

## Actual verification status for this supplied package

- **Passed:** 7 standalone scoring/model tests in the packaged extension.
- **Passed in a reconstructed test harness:** 9 tests covering scoring plus synthetic authentication/API/SQLite behavior; this is not the real HealthTrack test suite.
- **Validated on fictional held-out simulator data:** 81.15% predictive accuracy, 82.39% F1, ROC-AUC 0.8943 (NOT clinical performance).
- **Not yet verified:** integrated migration, full real repository pytest suite, browser dashboard, screenshot evidence, and conflict with alert-system feature branch.

**Submission rule:** Do not present pending tests or integration as passed. Update the Testing Results document with the real test output before the final assignment submission.
