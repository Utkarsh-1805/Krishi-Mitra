# Krishi Mitra - start the backend stack.
# Run from a normal PowerShell window:  .\start-backend.ps1
#
# Brings up Docker Desktop (if needed), then all backend containers
# (FastAPI + Postgres/PostGIS + Neo4j + Redis + ChromaDB), and waits
# until the API health check passes.

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "=== Krishi Mitra backend ===" -ForegroundColor Green

# 1. Make sure the Docker daemon is running.
$dockerUp = $false
try { docker info --format '{{.ServerVersion}}' 2>$null | Out-Null; if ($?) { $dockerUp = $true } } catch {}

if (-not $dockerUp) {
    Write-Host "Docker daemon not running - launching Docker Desktop..." -ForegroundColor Yellow
    Start-Process "$env:ProgramFiles\Docker\Docker\Docker Desktop.exe"
    $deadline = (Get-Date).AddSeconds(150)
    do {
        Start-Sleep 6
        try { docker info --format '{{.ServerVersion}}' 2>$null | Out-Null; if ($?) { $dockerUp = $true; break } } catch {}
        Write-Host "  ...waiting for Docker daemon"
    } until ((Get-Date) -gt $deadline)
}
if (-not $dockerUp) { Write-Host "Docker still not ready. Open Docker Desktop manually and retry." -ForegroundColor Red; exit 1 }
Write-Host "Docker is running." -ForegroundColor Green

# 2. Start the stack.
Write-Host "Starting containers..." -ForegroundColor Cyan
docker compose up -d

# 3. Wait for the API to answer.
Write-Host "Waiting for the backend health check..." -ForegroundColor Cyan
$deadline = (Get-Date).AddSeconds(60)
do {
    Start-Sleep 3
    try {
        $r = Invoke-WebRequest "http://localhost:8000/api/v1/health" -TimeoutSec 5 -UseBasicParsing
        if ($r.StatusCode -eq 200) { Write-Host "Backend ready: $($r.Content)" -ForegroundColor Green; break }
    } catch {}
} until ((Get-Date) -gt $deadline)

Write-Host ""
Write-Host "API docs:  http://localhost:8000/docs" -ForegroundColor Green
Write-Host "To see OTP codes during login:  docker compose logs backend --tail 5" -ForegroundColor DarkGray
