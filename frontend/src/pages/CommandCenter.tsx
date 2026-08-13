import {motion} from 'framer-motion';
import {Activity, Cpu, HardDrive, MemoryStick, Network, ShieldCheck, Wifi, Zap, Server, Usb} from 'lucide-react';
import {Core} from '../components/Core';
import {Metric} from '../components/Metric';
import {EventTable} from '../components/EventTable';
import {TelemetryChart} from '../components/TelemetryChart';
import type {Dashboard,Event,TelemetryPoint} from '../types';

const fmtBytes=(n:number)=>n>=1024**3?`${(n/1024**3).toFixed(1)} GB`:n>=1024**2?`${(n/1024**2).toFixed(0)} MB`:`${(n/1024).toFixed(0)} KB`;

function Stat({icon:Icon,label,value,sub,tone='normal'}:{icon:any;label:string;value:string|number;sub?:string;tone?:string}){
 return <motion.div className={`stat-card ${tone}`} initial={{opacity:0,y:8}} animate={{opacity:1,y:0}} transition={{duration:.3}}><div className="stat-icon"><Icon size={18}/></div><div><span>{label}</span><strong>{value}</strong>{sub&&<small>{sub}</small>}</div></motion.div>
}

export function CommandCenter({data,events,history,onSim}:{data:Dashboard|undefined;events:Event[];history:TelemetryPoint[];onSim:()=>void}){
 const s=data?.system;
 const points=history.length?history:(data?.telemetry_history??[]);
 const score=data?.security_score;
 const uptime=s?`${Math.floor(s.uptime_seconds/3600)}h ${Math.floor((s.uptime_seconds%3600)/60)}m`:'—';
 const active=data?.active_threats??0;
 const totalMem=s?.memory?.total?fmtBytes(s.memory.total):'—';
 const usedMem=s?.memory?.used?fmtBytes(s.memory.used):'—';
 return <>
  <header className="hero-header"><div><p className="eyebrow">SECURITY COMMAND CENTER · REAL WINDOWS TELEMETRY</p><h1>CYBER SHIELD X</h1><p className="hero-sub">Endpoint · Network · Device · AI · Security Lab</p></div><button className="primary demo-button" onClick={onSim}><Zap size={16}/> RUN SAFE ATTACK DEMO</button></header>

  <section className="status-strip"><span className="status-live"><i/> MONITORING ACTIVE</span><span>HOST: {s?.hostname??'CONNECTING'}</span><span>UPTIME: {uptime}</span><span>LAB: {data?.lab?.docker?'DOCKER READY':'LOCAL SAFE MODE'}</span></section>

  <section className="metrics">
   <Stat icon={ShieldCheck} label="SECURITY SCORE" value={score??'—'} sub={score!=null?'/ 100 · POSTURE':'COLLECTING TELEMETRY'} tone={score!=null&&score<60?'danger':'normal'}/>
   <Stat icon={Activity} label="ACTIVE THREATS" value={active} sub={active?'INVESTIGATION REQUIRED':'NO ACTIVE INCIDENTS'} tone={active?'danger':'good'}/>
   <Stat icon={Zap} label="SECURITY EVENTS" value={data?.events_today??events.length} sub="LIVE EVENT PIPELINE"/>
   <Stat icon={Cpu} label="PROCESSES" value={data?.process_count??points.at(-1)?.process_count??'—'} sub="WINDOWS PROCESS TABLE"/>
   <Stat icon={Network} label="CONNECTIONS" value={data?.network?.connections??points.at(-1)?.connections??'—'} sub="ACTIVE NETWORK"/>
   <Stat icon={Usb} label="DEVICES" value={data?.device_count??'—'} sub="PRESENT DEVICES"/>
   <Stat icon={Server} label="SERVICES" value={data?.service_count??'—'} sub="WINDOWS SERVICES"/>
   <Stat icon={Wifi} label="WI-FI / NETWORK" value={data?.network?'ONLINE':'—'} sub={data?.network?.adapters?.length?`${data.network.adapters.length} ADAPTERS`:'TELEMETRY'}/>
  </section>

  <section className="grid dashboard-grid">
   <section className="panel visual"><div className="panel-title">LIVE SECURITY CORE <span>REAL-TIME STATE</span></div><Core threat={active>0}/></section>
   <section className="panel posture">
    <div className="panel-title">SYSTEM HEALTH <span>READ-ONLY</span></div>
    <div className="health-ring"><div><b>{Math.round(s?.cpu?.percent??0)}%</b><small>CPU</small></div><div><b>{Math.round(s?.memory?.percent??0)}%</b><small>RAM</small></div><div><b>{Math.round((s?.disk as any)?.percent??0)}%</b><small>DISK</small></div></div>
    <div className="health-lines"><div><span>CPU</span><b>{s?.cpu?.percent??'—'}%</b></div><div><span>MEMORY</span><b>{s?.memory?.percent??'—'}% · {usedMem}/{totalMem}</b></div><div><span>DISK</span><b>{(s?.disk as any)?.percent??'—'}%</b></div><div><span>NETWORK</span><b>{data?.network?.connections??'—'} connections</b></div></div>
   </section>
   <section className="charts"><TelemetryChart title="CPU UTILIZATION" points={points} dataKey="cpu" color="var(--primary)" area/><TelemetryChart title="MEMORY UTILIZATION" points={points} dataKey="memory" color="var(--secondary)" area/><TelemetryChart title="NETWORK CONNECTIONS" points={points} dataKey="connections" color="#22c55e"/><TelemetryChart title="PROCESS ACTIVITY" points={points} dataKey="process_count" color="#f59e0b"/></section>
   <section className="panel network-summary"><div className="panel-title">NETWORK ACTIVITY <span>LIVE</span></div><div className="net-kpis"><Metric label="CONNECTIONS" value={data?.network?.connections??'—'}/><Metric label="UPLOAD" value={data?.network?fmtBytes(data.network.bytes_sent):'—'}/><Metric label="DOWNLOAD" value={data?.network?fmtBytes(data.network.bytes_recv):'—'}/></div><div className="adapter-list">{(data?.network?.adapters??[]).slice(0,5).map((a:any)=><div key={a.name}><span className={a.up?'adapter-up':'adapter-down'}/><b>{a.name}</b><small>{a.up?'UP':'DOWN'} · {a.speed_mbps??'—'} Mbps</small></div>)}</div></section>
   <section className="panel lab-card"><div className="panel-title">SECURITY LAB <span>DEMO ENVIRONMENT</span></div><div className="lab-state"><span className={data?.lab?.docker?'lab-online':'lab-local'}/><div><b>{data?.lab?.docker?'DOCKER LAB READY':'SAFE LOCAL SIMULATION READY'}</b><small>{data?.lab?.mode??'Checking environment'}</small></div></div><p>Run a benign multi-stage intrusion against the isolated demonstration pipeline. The Windows host is never targeted.</p><button className="secondary" onClick={onSim}>START SIMULATED INTRUSION</button></section>
   <section className="panel stream"><div className="panel-title">LIVE SECURITY EVENT STREAM <span>{events.length} EVENTS</span></div><EventTable events={events}/></section>
  </section>
 </>
}
