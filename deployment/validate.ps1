$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$python = Join-Path $PWD '.venv/Scripts/python.exe'
$oldSecret = $env:JWT_SECRET_KEY
$oldDatabase = $env:DATABASE_URL
try {
$env:JWT_SECRET_KEY = & $python -c "import secrets; print(secrets.token_hex(32))"
$env:DATABASE_URL = 'sqlite:///' + ((Join-Path ([System.IO.Path]::GetTempPath()) ('healthtrack-validation-' + [guid]::NewGuid() + '.db')) -replace '\\','/')
& $python -m alembic upgrade head
if ($LASTEXITCODE) { throw 'Migration failed' }
& $python -m pytest -o addopts='' -v --junitxml=docs/final-test-results-local.xml
if ($LASTEXITCODE) { throw 'Tests failed' }
& $python -c "from dashboard.run import app; from fastapi.testclient import TestClient; c=TestClient(app); assert c.get('/dashboard/').status_code == 200; assert c.get('/dashboard/_dash-layout').status_code == 200; print('Dashboard smoke checks passed')"
if ($LASTEXITCODE) { throw 'Dashboard smoke check failed' }

} finally {
    $env:JWT_SECRET_KEY = $oldSecret
    $env:DATABASE_URL = $oldDatabase
}
