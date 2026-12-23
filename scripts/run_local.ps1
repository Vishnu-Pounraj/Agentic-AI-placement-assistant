$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv\Scripts\Activate.ps1")) {
    Write-Host "[ERROR] Virtual environment not found. Run .\scripts\setup_local.ps1 first." -ForegroundColor Red
    exit 1
}

$projectRoot = (Get-Location).Path

Write-Host "Starting PrepPilot FastAPI Backend on http://127.0.0.1:8000 ..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$projectRoot'; .\.venv\Scripts\Activate.ps1; uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload"

Start-Sleep -Seconds 2

Write-Host "Starting PrepPilot React (Vite) Frontend on http://127.0.0.1:5173 ..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$projectRoot\frontend'; npm run dev -- --host 127.0.0.1 --port 5173"

Write-Host "PrepPilot is starting!" -ForegroundColor Green
Write-Host "  UI:   http://127.0.0.1:5173"
Write-Host "  Docs: http://127.0.0.1:8000/docs"
