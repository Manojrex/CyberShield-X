$compose = Join-Path $PSScriptRoot "..\security-lab\docker-compose.yml"
if (Get-Command docker -ErrorAction SilentlyContinue) { docker compose -f $compose up -d } else { Write-Host "Docker unavailable. Cyber Shield X will use its safe local simulation fallback." }
