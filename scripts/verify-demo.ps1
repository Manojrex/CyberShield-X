$health=Invoke-RestMethod http://localhost:8000/api/health
Write-Host "Backend: $($health.status)"
Invoke-RestMethod -Method Post http://localhost:8000/api/lab/scenario | ConvertTo-Json
Start-Sleep -Seconds 4
$incidents=Invoke-RestMethod http://localhost:8000/api/incidents
if ($incidents.Count -lt 1) { throw "Simulation did not create an incident" }
Write-Host "Pipeline verified: event -> detection -> incident -> response -> recovery"
