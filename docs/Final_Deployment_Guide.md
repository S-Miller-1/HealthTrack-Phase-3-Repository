# Deployment guide
Shawn Miller | MSCS-699-B01

Local educational deployment only. Use Python 3.11+, clone or extract the repository, and open PowerShell in its root. Run `deployment/setup.ps1`, then `.venv/Scripts/python.exe -m scripts.seed_demo` on an empty database and `.venv/Scripts/python.exe -m scripts.seed_dashboard` for fictional charts. Run `deployment/run.ps1` in the same shell. Browse http://127.0.0.1:8000/health, /docs and /dashboard/. Do not expose the server publicly. The setup script generates a session secret; retain a securely stored secret across restarts if sessions must persist. The .env example is a reference, not automatically loaded by the application; set environment variables explicitly. On Linux/macOS use python3 -m venv .venv, source .venv/bin/activate, pip install -r requirements.txt, export JWT_SECRET_KEY with a random value, python -m alembic upgrade head, python -m scripts.seed_demo, and python -m uvicorn dashboard.run:app --host 127.0.0.1 --port 8000. Stop with Ctrl+C. Do not seed a database containing real information.

## Release verification
Run `deployment/validate.ps1` in a separate PowerShell session after installing dependencies. It uses a disposable database and tests the dashboard HTTP mount and layout. Then execute the manual acceptance scenarios in Final_Testing_Results.md. Restart the original application in its normal shell.
