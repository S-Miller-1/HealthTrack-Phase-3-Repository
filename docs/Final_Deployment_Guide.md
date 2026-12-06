# Deployment guide
Shawn Miller | MSCS-699-B01

Install Python 3.11 or newer. Clone or extract the project, then open PowerShell in its root.

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\deployment\setup.ps1
# For a new demo database only:
.\.venv\Scripts\python.exe -m scripts.seed_demo
.\.venv\Scripts\python.exe -m scripts.seed_dashboard
.\deployment\run.ps1
```

Open http://127.0.0.1:8000/dashboard/, /docs or /health. Stop with Ctrl+C. Setup generates a session secret; store it securely if it must persist. The .env example is not loaded automatically.

On Linux/macOS, create and activate a virtual environment, install requirements.txt, export a random JWT_SECRET_KEY, run python -m alembic upgrade head, seed a new demo database as above, and start python -m uvicorn dashboard.run:app --host 127.0.0.1 --port 8000.

Run deployment/validate.ps1 separately to test with a disposable database. See [testing results](Final_Testing_Results.md). Use fictional data on localhost only.
