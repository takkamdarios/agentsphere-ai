$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
Write-Host "Starting AgentSphere Compose on host ports API=8010 UI=3010 Postgres=5433 Redis=6380"
docker compose up --build -d
docker compose ps
Write-Host "Health: http://localhost:8010/health"
