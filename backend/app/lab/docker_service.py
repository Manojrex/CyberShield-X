import shutil, subprocess

def status():
    docker = shutil.which("docker")
    if not docker: return {"docker": False, "lab": False, "falco": False, "mode": "safe local simulation"}
    try:
        result=subprocess.run([docker,"info"], capture_output=True, timeout=5)
        online=result.returncode == 0
    except Exception: online=False
    return {"docker": online, "lab": online, "falco": False, "mode": "docker ready" if online else "safe local simulation"}
