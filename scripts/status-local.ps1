$ErrorActionPreference = "Continue"
Set-Location (Split-Path $PSScriptRoot -Parent)
docker compose ps
try { Invoke-RestMethod http://localhost:8010/health | ConvertTo-Json -Compress } catch { $_.Exception.Message }
