$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
py -3 -m venv .venv
if ($LASTEXITCODE) { throw 'Virtual environment failed' }
$python = Join-Path $PWD '.venv/Scripts/python.exe'
& $python -m pip install -r requirements.txt
if ($LASTEXITCODE) { throw 'Dependency installation failed' }
if (!(Test-Path .env)) { Copy-Item .env.example .env }
if (!$env:JWT_SECRET_KEY) { $env:JWT_SECRET_KEY = & $python -c "import secrets; print(secrets.token_hex(32))" }
& $python -m alembic upgrade head
if ($LASTEXITCODE) { throw 'Migration failed' }
Write-Host 'Use deployment/run.ps1 in this session. Seed fictional accounts with .venv/Scripts/python.exe -m scripts.seed_demo.'
