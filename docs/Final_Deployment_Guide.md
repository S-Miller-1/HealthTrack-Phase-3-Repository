# Deployment guide

Shawn Miller | MSCS-699-B01

Install Python 3.11 or newer. Clone the repository or extract the project ZIP, then open PowerShell in the project folder.

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\deployment\setup.ps1
# For a new demo database only:
.\.venv\Scripts\python.exe -m scripts.seed_demo
.\.venv\Scripts\python.exe -m scripts.seed_dashboard
.\deployment\run.ps1
```

Open http://127.0.0.1:8000/dashboard/ to use the dashboard, http://127.0.0.1:8000/docs for the API, or http://127.0.0.1:8000/health to check service status. Press Ctrl+C to stop the server.

Setup creates a random secret for the PowerShell session if one is not already set. Use the same session to start the server. Store the secret securely if it needs to persist. The .env example is not loaded automatically.

On Linux or macOS, create and activate a virtual environment, install the dependencies in requirements.txt, set a random JWT_SECRET_KEY and run `python -m alembic upgrade head`. For a new demo database, run `python -m scripts.seed_demo` and `python -m scripts.seed_dashboard`. Start the server with:

```sh
python -m uvicorn dashboard.run:app --host 127.0.0.1 --port 8000
```

After setup, run `deployment/validate.ps1` in a separate PowerShell session to validate the application against a disposable database. The script writes a new local JUnit report; retain the submitted report separately if repeating the tests. See the [testing results](Final_Testing_Results.md).

Use fictional data on localhost only.
