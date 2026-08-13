import {useEffect,useState} from 'react';
import {createRoot} from 'react-dom/client';
import {Shield,Activity,Network,Wifi,MonitorCog,Cpu,Boxes,FlaskConical,BrainCircuit,FileText,Settings,Sun,Cloud,KeyRound,Router,SearchCheck} from 'lucide-react';
import {get,post} from './services/api';
import type {Dashboard,Event,Incident,Process,Connection,TelemetryPoint} from './types';
import {themes,type ThemeKey} from './themes/themes';
import {CommandCenter} from './pages/CommandCenter'; import {DetailPage} from './pages/DetailPage'; import './styles.css';

const navigation=['COMMAND CENTER','THREAT CENTER','LIVE MONITORING','WINDOWS SECURITY','SYSTEM HEALTH','WI-FI & NETWORK','NETWORK CONNECTIONS','PROCESSES','SERVICES','STARTUP','EXTERNAL DEVICES','PHISHGUARD','NETWATCH','DEVICEGUARD','ZEROTRUSTX','SOC SIMULATOR','MALWARE ANALYZER','CLOUDSENTINEL','SECURE ACCESS','IOT SECURITY','THREAT HUNTING','IOC INTELLIGENCE','MITRE ATT&CK','INCIDENTS','EVIDENCE','QUARANTINE','SELF-HEALING','SECURITY LAB','ATTACK SIMULATOR','AI SECURITY ANALYST','REPORTS','SETTINGS'];
const icons=[Shield,Shield,Activity,Shield,Cpu,Wifi,Network,Cpu,Boxes,Boxes,Boxes,SearchCheck,Network,Boxes,KeyRound,FlaskConical,Activity,Cloud,KeyRound,Router,Activity,Activity,Activity,Shield,FileText,Boxes,Activity,FlaskConical,FlaskConical,BrainCircuit,FileText,Settings];

async function safe<T>(path:string,fallback:T):Promise<T>{try{return await get<T>(path)}catch{return fallback}}

function App(){
 const [page,setPage]=useState('COMMAND CENTER'),[data,setData]=useState<Dashboard>(),[events,setEvents]=useState<Event[]>([]),[incidents,setIncidents]=useState<Incident[]>([]),[analyst,setAnalyst]=useState(''),[processes,setProcesses]=useState<Process[]>([]),[connections,setConnections]=useState<Connection[]>([]),[security,setSecurity]=useState<unknown>({}),[wifi,setWifi]=useState<unknown>({}),[devices,setDevices]=useState<unknown>({}),[services,setServices]=useState<unknown>({}),[history,setHistory]=useState<TelemetryPoint[]>([]),[backendError,setBackendError]=useState(false),[theme,setTheme]=useState<ThemeKey>(()=>(localStorage.getItem('cyber-shield-theme') as ThemeKey)||'dark');
 const reload=async()=>{
  const [d,e,i,a,p,c,s,w,dev,svc,h]=await Promise.all([
   safe<Dashboard>('/dashboard',undefined as any),safe<Event[]>('/events',[]),safe<Incident[]>('/incidents',[]),safe<{analysis:string}>('/analyst',{analysis:''}),safe<Process[]>('/processes',[]),safe<Connection[]>('/connections',[]),safe<unknown>('/security',{}),safe<unknown>('/wifi',{}),safe<unknown>('/devices',{}),safe<unknown>('/services',{}),safe<TelemetryPoint[]>('/telemetry/history',[])
  ]);
  const validDashboard=!!d?.system;
  if(validDashboard)setData(d);
  setEvents(e);setIncidents(i);setAnalyst(a.analysis);setProcesses(p);setConnections(c);setSecurity(s);setWifi(w);setDevices(dev);setServices(svc);setHistory(h);
  setBackendError(!validDashboard && e.length===0 && h.length===0);
 };
 useEffect(()=>{reload();const timer=setInterval(reload,5000);let ws:WebSocket|undefined;try{ws=new WebSocket(`ws://${location.hostname}:8000/ws/events`);ws.onmessage=()=>reload();ws.onerror=()=>{};}catch{}return()=>{clearInterval(timer);ws?.close()}},[]);
 useEffect(()=>{const value=themes[theme];for(const [key,color] of Object.entries(value))document.documentElement.style.setProperty('--'+key,color);localStorage.setItem('cyber-shield-theme',theme)},[theme]);
 const run=async()=>{await post('/lab/scenario');setPage('COMMAND CENTER');setTimeout(reload,250)};
 return <div className="app"><aside><div className="brand"><Shield/><div><b>CYBER SHIELD</b><small>X · SECURITY OPS</small></div></div><nav>{navigation.map((name,index)=>{const Icon=icons[index]||Activity;return <button onClick={()=>setPage(name)} className={page===name?'active':''} key={name}><Icon size={16}/><span>{name}</span></button>})}</nav><div className="sidebar-foot"><span className="live"/> HOST MONITORING ACTIVE</div></aside><div className="content"><div className="top"><span>● {backendError?'CHECKING BACKEND':'BACKEND ONLINE'}</span><span>● REAL TELEMETRY</span><label><Sun size={15}/><select value={theme} onChange={event=>setTheme(event.target.value as ThemeKey)} aria-label="Theme">{Object.entries(themes).map(([key,value])=><option value={key} key={key}>{value.name}</option>)}</select></label></div>{page==='COMMAND CENTER'?<CommandCenter data={data} events={events} history={history} onSim={run}/>:<DetailPage page={page} events={events} incidents={incidents} analyst={analyst} processes={processes} connections={connections} security={security} wifi={wifi} devices={devices} services={services} onSim={run}/>}</div></div>
}
createRoot(document.getElementById('root')!).render(<App/>);
