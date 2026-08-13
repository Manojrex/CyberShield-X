export type Dashboard={
 security_score:number|null;
 security_score_state?:string;
 active_threats:number;
 events_today:number;
 process_count?:number;
 device_count?:number;
 service_count?:number;
 system:{hostname:string;username?:string;os?:string;uptime_seconds:number;cpu:{percent:number;model?:string;cores?:number};memory:{percent:number;total?:number;used?:number;available?:number};disk:{percent:number;total?:number;used?:number;free?:number}|Record<string,unknown>};
 network:{connections:number;bytes_recv:number;bytes_sent:number;adapters?:unknown[]};
 security?:Record<string,unknown>;
 telemetry_history?:TelemetryPoint[];
 lab:{docker:boolean;falco:boolean;mode:string};
};
export type Event={id:number;event_id?:string;timestamp:string;source:string;event_type:string;severity:string;risk:number;risk_score?:number;status:string;details:Record<string,unknown>};
export type Incident={id:number;title:string;severity:string;score:number;status:string;created_at:string;evidence:Record<string,any>};
export type Process={pid:number;name:string;cpu_percent:number|null;memory_percent:number|null;memory_bytes:number|null;username:string|null;create_time:number|null;exe:string|null;ppid:number|null;status:string|null};
export type Connection={local_address:string;remote_address:string;status:string;pid:number|null;type:string};
export type TelemetryPoint={timestamp:string;cpu:number;memory:number;disk:number;bytes_sent:number;bytes_recv:number;connections:number;process_count:number};
