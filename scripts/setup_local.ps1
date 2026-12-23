$ErrorActionPreference = "Stop"

Write-Host "=== PrepPilot Local Setup ===" -ForegroundColor Cyan

if (-not (Test-Path ".venv")) {
    Write-Host "Creating Python virtual environment (.venv)..."
    python -m venv .venv
}

.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip

Write-Host "Installing backend dependencies..."
pip install -r requirements-backend.txt

Write-Host "Installing React frontend dependencies..."
Push-Location frontend
npm install
Pop-Location

Write-Host "NOTE: Install AI/RAG/Voice packages with: pip install -r requirements-ai.txt" -ForegroundColor Yellow

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "[ACTION] Created .env from .env.example. Set your GROQ_API_KEY and MySQL password inside .env!" -ForegroundColor Yellow
}

Write-Host "Next steps:" -ForegroundColor Green
Write-Host "  1. Edit .env with your GROQ_API_KEY and local MySQL credentials"
Write-Host "  2. Start MySQL 8.0 (or: docker compose -f docker-compose.local.yml up -d)"
Write-Host "  3. python scripts/init_db.py"
Write-Host "  4. python scripts/seed_data.py"
Write-Host "  5. python scripts/cache_embeddings.py   (optional one-time download)"
Write-Host "  6. .\scripts\run_local.ps1"
