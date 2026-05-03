Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "AI Contract Risk Review Agent - Setup" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

if (-Not (Test-Path .env)) {
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "✓ .env file created" -ForegroundColor Green
    Write-Host ""
    Write-Host "⚠️  IMPORTANT: Edit .env and add your OPENAI_API_KEY" -ForegroundColor Red
    Write-Host ""
} else {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
}

Write-Host "Creating required directories..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path data/raw | Out-Null
New-Item -ItemType Directory -Force -Path data/processed | Out-Null
New-Item -ItemType Directory -Force -Path reports | Out-Null
Write-Host "✓ Directories created" -ForegroundColor Green
Write-Host ""

Write-Host "Starting Docker services..." -ForegroundColor Yellow
docker-compose -f docker/docker-compose.yml up -d
Write-Host "✓ Docker services started" -ForegroundColor Green
Write-Host ""

Write-Host "Waiting for services to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 10
Write-Host ""

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Edit .env and add your OPENAI_API_KEY"
Write-Host "2. Download CUAD dataset from https://huggingface.co/datasets/cuad"
Write-Host "3. Run: python ingestion/ingest_cuad.py --json-path path/to/CUADv1.json"
Write-Host "4. Test: python scripts/test_system.py"
Write-Host ""
Write-Host "API Documentation: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "Qdrant Dashboard: http://localhost:6333/dashboard" -ForegroundColor Cyan
Write-Host ""
