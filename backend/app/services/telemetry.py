import json, platform, socket, time, getpass
import psutil
from ..utils.subprocess_safe import powershell_json


def unavailable(reason="UNAVAILABLE"):
    return {"available": False, "message": reason}


def _json(script):
    value = powershell_json(script)
    try:
        return json.loads(value) if value else None
    except (json.JSONDecodeError, TypeError):
        return None


def _safe_battery():
    try:
        battery = psutil.sensors_battery()
        if battery is None:
            return unavailable("BATTERY UNAVAILABLE")
        return {"available": True, "percent": battery.percent, "plugged": battery.power_plugged}
    except (OSError, RuntimeError):
        return unavailable("BATTERY UNAVAILABLE")


def _safe_disk_path():
    if platform.system() == "Windows":
        return "C:\\"
    return "/"


def system_snapshot():
    mem = psutil.virtual_memory()
    try:
        disk = psutil.disk_usage(_safe_disk_path())
    except OSError:
        disk = None
    boot = psutil.boot_time()
    cpu_name = platform.processor() or "UNAVAILABLE"
    gpu = _json("Get-CimInstance Win32_VideoController | Select-Object -First 1 Name,DriverVersion | ConvertTo-Json -Compress") if platform.system() == "Windows" else None
    return {
        "hostname": socket.gethostname(),
        "username": getpass.getuser(),
        "os": platform.platform(),
        "windows_build": platform.version() if platform.system() == "Windows" else "UNAVAILABLE",
        "cpu": {"model": cpu_name, "percent": psutil.cpu_percent(interval=None), "cores": psutil.cpu_count(logical=True)},
        "memory": {"total": mem.total, "used": mem.used, "available": mem.available, "percent": mem.percent},
        "disk": {"total": disk.total, "used": disk.used, "free": disk.free, "percent": disk.percent} if disk else unavailable("DISK UNAVAILABLE"),
        "uptime_seconds": max(0, int(time.time() - boot)),
        "battery": _safe_battery(),
        "gpu": gpu or unavailable("GPU UNAVAILABLE"),
    }


def network_snapshot():
    counters = psutil.net_io_counters()
    adapters = []
    stats = psutil.net_if_stats()
    for name, values in psutil.net_if_addrs().items():
        ips = [v.address for v in values if getattr(v.family, "name", "") in ("AF_INET", "AF_INET6")]
        mac = next((v.address for v in values if getattr(v.family, "name", "") in ("AF_LINK", "AF_PACKET")), "UNAVAILABLE")
        stat = stats.get(name)
        adapters.append({"name": name, "addresses": ips, "mac": mac, "up": stat.isup if stat else False, "speed_mbps": stat.speed if stat else None})
    try:
        connection_count = len(psutil.net_connections(kind="inet"))
    except psutil.Error:
        connection_count = 0
    return {"adapters": adapters, "bytes_sent": counters.bytes_sent, "bytes_recv": counters.bytes_recv, "connections": connection_count}


def processes(limit=150):
    rows = []
    for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent", "memory_info", "username", "create_time", "exe", "ppid", "status"]):
        try:
            item = dict(p.info)
            info = item.get("memory_info")
            item["memory_bytes"] = info.rss if info else None
            item.pop("memory_info", None)
            rows.append(item)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return sorted(rows, key=lambda x: x.get("memory_percent") or 0, reverse=True)[:limit]


def connections(limit=250):
    result = []
    try:
        raw = psutil.net_connections(kind="inet")[:limit]
    except psutil.Error:
        raw = []
    for c in raw:
        result.append({"family": str(c.family), "type": str(c.type), "local_address": f"{c.laddr.ip}:{c.laddr.port}" if c.laddr else "UNAVAILABLE", "remote_address": f"{c.raddr.ip}:{c.raddr.port}" if c.raddr else "—", "status": c.status, "pid": c.pid})
    return result


def wifi_snapshot():
    if platform.system() != "Windows":
        return unavailable("WI-FI UNAVAILABLE ON THIS PLATFORM")
    raw = powershell_json("netsh wlan show interfaces")
    if not raw:
        return unavailable("WI-FI DETAILS UNAVAILABLE")
    fields = {}
    for line in raw.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip().lower()] = value.strip()
    state = fields.get("state")
    return {"available": bool(state), "state": state or "UNAVAILABLE", "ssid": fields.get("ssid", "UNAVAILABLE"), "signal": fields.get("signal", "UNAVAILABLE"), "channel": fields.get("channel", "UNAVAILABLE"), "radio": fields.get("radio type", "UNAVAILABLE"), "authentication": fields.get("authentication", "UNAVAILABLE"), "cipher": fields.get("cipher", "UNAVAILABLE"), "receive_rate": fields.get("receive rate (mbps)", "UNAVAILABLE"), "transmit_rate": fields.get("transmit rate (mbps)", "UNAVAILABLE")}


def windows_services():
    if platform.system() != "Windows":
        return unavailable("SERVICES UNAVAILABLE ON THIS PLATFORM")
    items = _json("Get-CimInstance Win32_Service | Select-Object -First 300 Name,DisplayName,State,StartMode | ConvertTo-Json -Compress")
    if not items:
        return unavailable("PERMISSION REQUIRED OR SERVICES UNAVAILABLE")
    return {"available": True, "items": items if isinstance(items, list) else [items]}


def devices():
    disks = [{"name": p.device, "mount": p.mountpoint, "type": p.fstype, "kind": "storage"} for p in psutil.disk_partitions()]
    if platform.system() != "Windows":
        return {"available": True, "items": disks}
    pnp = _json("Get-PnpDevice -PresentOnly | Select-Object -First 200 FriendlyName,Class,Status,InstanceId | ConvertTo-Json -Compress")
    items = disks + ([{"name": x.get("FriendlyName") or "UNAVAILABLE", "kind": x.get("Class") or "other", "status": x.get("Status"), "id": x.get("InstanceId")} for x in pnp] if isinstance(pnp, list) else [])
    return {"available": True, "items": items}


def security_snapshot():
    if platform.system() != "Windows":
        return {"host_protection": "read-only", "defender": unavailable("DEFENDER UNAVAILABLE"), "firewall": unavailable("FIREWALL UNAVAILABLE")}
    firewall = _json("Get-NetFirewallProfile | Select-Object Name,Enabled | ConvertTo-Json -Compress")
    defender = _json("Get-MpComputerStatus | Select-Object AMServiceEnabled,AntivirusEnabled,RealTimeProtectionEnabled,AntivirusSignatureLastUpdated | ConvertTo-Json -Compress")
    return {"host_protection": "read-only", "defender": defender or unavailable("PERMISSION REQUIRED OR UNAVAILABLE"), "firewall": firewall or unavailable("PERMISSION REQUIRED OR UNAVAILABLE")}
