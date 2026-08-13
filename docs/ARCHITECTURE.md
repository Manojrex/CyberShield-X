# Architecture

React/Vite provides the command center and consumes FastAPI REST plus `/ws/events`. FastAPI collects read-only `psutil` telemetry, writes security events and incidents to SQLite, and runs the scoped lab simulation pipeline. Docker/Falco are optional integrations and never control the Windows host.
