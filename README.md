# Cyber Shield X

Cyber Shield X is a local Windows security command center. It reads host telemetry only and uses a separately scoped, benign demonstration pipeline for detection, scoring, incident response, recovery, and reporting. Values unavailable to the signed-in Windows user are explicitly surfaced as `UNAVAILABLE` or `PERMISSION REQUIRED`.

## Start

1. Install Python 3.10+ and Node.js 20+.
2. Run `start-cybershield.bat` from this folder.
3. Open `http://localhost:5173`.

For a manual backend start: `py -3 -m uvicorn backend.app.main:app --port 8000`.

## Demo

Select **RUN SAFE SIMULATION**. It inserts three explicitly simulated lab events, detects MITRE-mapped activity, persists an incident, broadcasts it over WebSocket, then completes contained recovery. The Windows host is never targeted.

Docker is optional; without it the app presents the safe in-process simulation fallback. Falco requires a compatible Linux/WSL2 Docker environment and is correctly surfaced as offline when unavailable. Docker containers are never started automatically by the Windows telemetry service.
