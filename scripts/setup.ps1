$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)

if (-not (Test-Path ".venv")) {
    python -m venv .venv
}
& .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
if (-not (Test-Path ".env")) {
    Copy-Item .env.example .env
}
& .\.venv\Scripts\python.exe -c "from config import settings; from storage.db import connect, initialize; connection=connect(settings.database_path); initialize(connection); connection.close()"
Write-Host "SeriGo environment is ready."
