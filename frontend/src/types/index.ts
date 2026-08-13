export type Dashboard={security_score:number|null;security_score_state?:string;active_threats:number;events_today:number;system:{hostname:string;uptime_seconds:number;cpu:{percent:number};memory:{percent:number};disk:{percent:number}};network:{connections:number;bytes_recv:number;bytes_sent:number};lab:{docker:boolean;falco:boolean;mode:string}};
export type Event={id:number;timestamp:string;source:string;event_type:string;severity:string;risk:number;status:string;details:Record<string,unknown>};
export type Incident={id:number;title:string;severity:string;score:number;status:string;created_at:string;evidence:Record<string,unknown>};
export type Process={pid:number;name:string;cpu_percent:number|null;memory_percent:number|null;memory_bytes:number|null;username:string|null;create_time:number|null;exe:string|null;ppid:number|null;status:string|null};
export type Connection={local_address:string;remote_address:string;status:string;pid:number|null;type:string};
export type TelemetryPoint={timestamp:string;cpu:number;memory:number;disk:number;bytes_sent:number;bytes_recv:number;connections:number;process_count:number};
