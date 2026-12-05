$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
if ($env:JWT_SECRET_KEY.Length -lt 32) { throw 'Set JWT_SECRET_KEY to a random secret of at least 32 characters' }
& .venv/Scripts/python.exe -m uvicorn dashboard.run:app --host 127.0.0.1 --port 8000
