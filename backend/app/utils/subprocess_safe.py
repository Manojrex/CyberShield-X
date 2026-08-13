"""Narrow read-only subprocess wrapper used only for Windows inventory."""
import subprocess

def powershell_json(script: str, timeout: int = 6):
    """Run a fixed internal PowerShell query. No UI-provided command is accepted."""
    try:
        completed = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", script],
            capture_output=True, text=True, timeout=timeout, check=False,
        )
        return completed.stdout.strip() if completed.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None
