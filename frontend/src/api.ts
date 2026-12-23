export async function api<T>(path:string,options:RequestInit={}):Promise<T>{
  const response=await fetch('/api'+path,{...options,headers:{'Content-Type':'application/json',...options.headers}})
  if(!response.ok){let message='Request failed';try{const data=await response.json();message=typeof data.detail==='string'?data.detail:JSON.stringify(data.detail)}catch{};throw new Error(message)}
  if(response.status===204)return undefined as T
  return response.json() as Promise<T>
}
export const post=<T>(path:string,data:unknown={})=>api<T>(path,{method:'POST',body:JSON.stringify(data)})
export function query(values:Record<string,string>){const q=new URLSearchParams(Object.entries(values).filter(([,v])=>v));return q.size?'?'+q.toString():''}

