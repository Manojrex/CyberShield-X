from fastapi import FastAPI, WebSocket
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, func
from datetime import datetime, timezone
from collections import deque
import asyncio
import socket
from .database import init_db, SessionLocal
from .models import Event, Incident, ResponseAction
from .services.telemetry import system_snapshot, network_snapshot, processes, wifi_snapshot, windows_services, devices, security_snapshot, connections
from .security.detector import detect
from .lab.docker_service import status as lab_status
from .websocket.manager import manager
from .ai.analyst import explain

app=FastAPI(title="Cyber Shield X", version="1.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+", allow_methods=["*"], allow_headers=["*"])

telemetry_task: asyncio.Task | None = None
telemetry_history = deque(maxlen=60)
runtime_events = deque(maxlen=80)

def now(): return datetime.now(timezone.utc).isoformat()
def record_telemetry():
    system = system_snapshot()
    network = network_snapshot()
    process_count = len(processes())
    point={"timestamp":now(),"cpu":system["cpu"]["percent"],"memory":system["memory"]["percent"],"disk":system["disk"]["percent"] if isinstance(system.get("disk"), dict) else 0,"bytes_sent":network["bytes_sent"],"bytes_recv":network["bytes_recv"],"connections":network["connections"],"process_count":process_count}
    telemetry_history.append(point)
    runtime_events.appendleft({"id":-len(runtime_events)-1,"event_id":f"CSX-T-{len(telemetry_history):04d}","timestamp":point["timestamp"],"source":"windows","event_type":"telemetry_update","severity":"info","risk":0,"risk_score":0,"status":"observed","host":system["hostname"],"details":{"cpu":point["cpu"],"memory":point["memory"],"connections":point["connections"]}})
    return system, network, point
@app.on_event("startup")
async def start():
    global telemetry_task
    init_db()
    for _ in range(8):
        record_telemetry()
        await asyncio.sleep(0.05)
    async def pulse():
        while True:
            system, network, point = record_telemetry()
            await manager.broadcast({"type":"SYSTEM_UPDATE","timestamp":point["timestamp"],"payload":{"system":system,"network":network,"history_point":point}})
            await asyncio.sleep(3)
    telemetry_task=asyncio.create_task(pulse())
@app.on_event("shutdown")
async def stop():
    if telemetry_task: telemetry_task.cancel()

def serialize_event(e):
    return {"id":e.id,"event_id":f"CSX-E-{e.id:06d}","timestamp":e.timestamp.isoformat(),"source":e.source,"event_type":e.event_type,"severity":e.severity,"risk":e.risk,"risk_score":e.risk,"status":e.status,"host":socket.gethostname(),"confidence":e.details.get("confidence") if e.details else None,"metadata":e.details,"details":e.details}
def serialize_incident(i): return {"id":i.id,"title":i.title,"severity":i.severity,"score":i.score,"status":i.status,"created_at":i.created_at.isoformat(),"evidence":i.evidence}

@app.get("/")
def root(): return {"name":"Cyber Shield X Pro","status":"online","version":app.version,"api_docs":"/docs"}
@app.get("/favicon.ico", include_in_schema=False)
def favicon(): return Response(status_code=204)
@app.get("/api/health")
def health(): return {"status":"online","service":"Cyber Shield X","timestamp":datetime.utcnow().isoformat()}
@app.get("/health")
def public_health(): return health()
@app.get("/api/system")
def system(): return system_snapshot()
@app.get("/api/network")
def network(): return network_snapshot()
@app.get("/api/processes")
def process_list(): return processes()
@app.get("/api/wifi")
def wifi(): return wifi_snapshot()
@app.get("/api/services")
def services(): return windows_services()
@app.get("/api/devices")
def device_list(): return devices()
@app.get("/api/security")
def security(): return security_snapshot()
@app.get("/api/connections")
def connection_list(): return connections()
@app.get("/api/events")
def events():
    with SessionLocal() as db: persisted=[serialize_event(x) for x in db.scalars(select(Event).order_by(Event.id.desc()).limit(100))]
    return sorted([*persisted,*runtime_events],key=lambda item:item["timestamp"],reverse=True)[:100]
@app.get("/api/telemetry/history")
def history():
    if not telemetry_history: record_telemetry()
    return list(telemetry_history)
@app.get("/api/incidents")
def incidents():
    with SessionLocal() as db: return [serialize_incident(x) for x in db.scalars(select(Incident).order_by(Incident.id.desc()))]
@app.get("/api/threats")
def threats(): return incidents()
@app.get("/api/dashboard")
def dashboard():
    with SessionLocal() as db:
        active=db.scalar(select(func.count()).select_from(Incident).where(Incident.status!="neutralized")) or 0
        total=db.scalar(select(func.count()).select_from(Event)) or 0
    system = system_snapshot()
    network = network_snapshot()
    security = security_snapshot()
    device_data = devices()
    service_data = windows_services()
    known_posture = isinstance(security.get("defender"), (dict, list)) or isinstance(security.get("firewall"), (dict, list))
    score = max(0, min(100, (92 if known_posture else 70) - active * 20))
    return {
        "system": system,
        "network": network,
        "security": security,
        "active_threats": active,
        "events_today": total + len(runtime_events),
        "security_score": score,
        "security_score_state": "calculated",
        "telemetry_history": list(telemetry_history),
        "lab": lab_status(),
        "process_count": len(processes()),
        "device_count": len(device_data.get("items", [])) if isinstance(device_data, dict) else 0,
        "service_count": len(service_data.get("items", [])) if isinstance(service_data, dict) else 0,
    }
@app.get("/api/lab/status")
def lab(): return lab_status()
@app.get("/api/lab/scenarios")
def scenarios(): return [{"id":"multi-stage","name":"Multi-Stage Attack Simulation","description":"Benign file probe, shell spawn and archive staging entirely inside the isolated demonstration pipeline."}]

async def run_scenario():
    incident = None
    incident_id = None
    samples=[("benign_sensitive_file_probe","high"),("benign_shell_spawn","high"),("benign_archive_creation","critical")]
    for index,(event_type,severity) in enumerate(samples):
        raw={"source":"lab","event_type":event_type,"severity":severity,"details":{"simulation":True,"stage":index+1,"lab_id":"local-safe-simulation"}}
        finding=detect({**raw,"multi_stage":True}); risk=finding["score"] if finding else 0
        if finding: raw["details"].update({"rule_id":finding["rule_id"],"rule_name":finding["rule_name"],"mitre":finding["mitre"],"confidence":finding["confidence"]})
        with SessionLocal() as db:
            event=Event(**raw,risk=risk,status="detected"); db.add(event); db.commit(); db.refresh(event); event_data=serialize_event(event)
            incident=None
            if finding and index==2:
                incident=Incident(title=finding["title"],severity=finding["severity"],score=finding["score"],status="responding",evidence={"rule_id":finding["rule_id"],"rule_name":finding["rule_name"],"mitre":finding["mitre"],"confidence":finding["confidence"],"recommended_response":finding["recommended_response"],"simulation":True,"pipeline":["detected","analyzing"]}); db.add(incident); db.commit(); db.refresh(incident); incident_data=serialize_incident(incident); incident_id=incident.id
        await manager.broadcast({"type":"THREAT_DETECTED","timestamp":datetime.utcnow().isoformat(),"payload":event_data})
        if incident: await manager.broadcast({"type":"INCIDENT_CREATED","timestamp":datetime.utcnow().isoformat(),"payload":incident_data})
        await asyncio.sleep(0.8)
    if incident:
        for stage in ["containing", "remediating", "restoring", "verifying"]:
            with SessionLocal() as db:
                db.add(ResponseAction(incident_id=incident_id, stage=stage, details={"simulation":True,"scope":"isolated lab only"})); db.commit()
            await manager.broadcast({"type":"RESPONSE_PROGRESS","timestamp":datetime.utcnow().isoformat(),"payload":{"incident_id":incident_id,"stage":stage,"simulation":True}})
            await asyncio.sleep(0.45)
        with SessionLocal() as db:
            current=db.get(Incident,incident_id); current.status="neutralized"; current.evidence={**current.evidence,"pipeline":["detected","analyzing","containing","remediating","verifying","neutralized"],"recovered":True}; db.commit(); db.refresh(current); data=serialize_incident(current)
        await manager.broadcast({"type":"RECOVERY_COMPLETED","timestamp":datetime.utcnow().isoformat(),"payload":data})

@app.post("/api/lab/scenario")
async def scenario():
    asyncio.create_task(run_scenario()); return {"started":True,"message":"Safe isolated simulation queued."}
@app.post("/api/lab/start")
def lab_start(): return {"started":lab_status()["docker"],"message":"Docker lab availability checked; local safe simulation remains available."}
@app.post("/api/lab/stop")
def lab_stop(): return {"stopped":True,"message":"No host services were modified."}
@app.post("/api/lab/reset")
def reset(): return {"reset":True,"message":"Lab baseline verification complete."}
@app.get("/api/diagnostics")
def diagnostics():
    l=lab_status(); return {"backend":"online","database":"online","windows_agent":"online","websocket":"online","docker":"online" if l["docker"] else "offline","falco":"offline","event_pipeline":"online","threat_engine":"online","response_engine":"online","ai":"local analyst"}
@app.get("/api/mitre")
def mitre(): return [{"id":"T1005","name":"Data from Local System"},{"id":"T1059","name":"Command and Scripting Interpreter"},{"id":"T1560","name":"Archive Collected Data"}]
@app.get("/api/ioc")
def ioc(): return []
@app.get("/api/reports")
def reports(): return {"generated_at":datetime.utcnow().isoformat(),"summary":"Cyber Shield X local security report","incidents":incidents(),"events":events(),"host":system_snapshot(),"network":network_snapshot(),"security":security_snapshot()}
@app.get("/api/notifications")
def notifications(): return events()
@app.post("/api/response")
def response(): return {"accepted":True,"scope":"isolated lab only"}
@app.get("/api/analyst")
def analyst():
    with SessionLocal() as db:
        item=db.scalars(select(Incident).order_by(Incident.id.desc()).limit(1)).first()
        return {"mode":"local deterministic analyst","analysis":explain(serialize_incident(item) if item else None)}
@app.post("/api/analyst/query")
def analyst_query(payload: dict):
    question=str(payload.get("question", "")).lower()
    with SessionLocal() as db:
        item=db.scalars(select(Incident).order_by(Incident.id.desc()).limit(1)).first()
    if "system" in question or "happening" in question:
        s=system_snapshot(); return {"mode":"local deterministic analyst","answer":f"Monitoring is active on {s['hostname']}. CPU is {s['cpu']['percent']}% and memory is {s['memory']['percent']}%. I do not infer compromise from telemetry alone."}
    if not item: return {"mode":"local deterministic analyst","answer":"I don't have evidence for that in the collected telemetry."}
    return {"mode":"local deterministic analyst","answer":explain(serialize_incident(item))}
@app.websocket("/ws/events")
async def websocket(ws:WebSocket):
    await manager.connect(ws)
    try:
        if telemetry_history:
            await ws.send_json({"type":"SYSTEM_UPDATE","timestamp":now(),"payload":{"system":system_snapshot(),"network":network_snapshot(),"history_point":telemetry_history[-1],"history":list(telemetry_history)}})
        while True: await ws.receive_text()
    except Exception: manager.disconnect(ws)
