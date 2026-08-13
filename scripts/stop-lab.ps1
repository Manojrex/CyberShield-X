$compose = Join-Path $PSScriptRoot "..\security-lab\docker-compose.yml"
if (Get-Command docker -ErrorAction SilentlyContinue) { docker compose -f $compose down }
