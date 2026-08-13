const base='http://localhost:8000/api';
export async function get<T>(path:string):Promise<T>{const r=await fetch(base+path);if(!r.ok)throw new Error('Backend offline');return r.json() as Promise<T>}
export async function post<T>(path:string, body?:unknown):Promise<T>{const r=await fetch(base+path,{method:'POST',headers:body?{'Content-Type':'application/json'}:undefined,body:body?JSON.stringify(body):undefined});if(!r.ok)throw new Error('Request failed');return r.json() as Promise<T>}
