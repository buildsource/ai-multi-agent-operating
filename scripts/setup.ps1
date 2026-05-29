Write-Host "=== AI Multi-Agent OS Setup ===" -ForegroundColor Cyan

Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
Set-Location backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements/dev.txt
Set-Location ..

Write-Host "Installing frontend dependencies..." -ForegroundColor Yellow
Set-Location frontend
npm install
Set-Location ..

Write-Host "Setting up environment..." -ForegroundColor Yellow
Copy-Item .env.example .env -ErrorAction SilentlyContinue

Write-Host "Starting Docker services..." -ForegroundColor Yellow
docker compose up -d postgres redis

Write-Host "Running database migrations..." -ForegroundColor Yellow
Set-Location backend
alembic upgrade head
Set-Location ..

Write-Host "Setup complete! Run 'make dev' to start development." -ForegroundColor Green
