export type Level='easy'|'medium'|'hard'|'expert'
export type Category='object'|'spatial'|'route'|'obstacle'|'connectivity'|'multistep'
export interface Question {id:string;text:string;category:Category;difficulty:Level;format:string;answer:string|number|string[];method:string}
export interface Challenge {id:string;image_id:string;image_url:string;svg_url:string;seed:number;difficulty:Level;saved:boolean;created_at:string;questions:Question[]}
export interface Model {id:string;name:string;provider:string;is_mock:boolean;configured:boolean}
export interface Metrics {total:number;correct:number;errors:number;accuracy:number;avg_ms:number}
export interface NamedMetrics extends Metrics {name:string;id?:string;is_mock?:boolean}
export interface Analytics {images:number;questions:number;runs:number;overall:Metrics;categories:NamedMetrics[];difficulties:NamedMetrics[];models:NamedMetrics[];failures:{name:string;count:number}[]}
export interface Result {question_id:string|null;question:string;category:string;difficulty:string;expected:unknown;response:unknown;correct:boolean;status:string;latency_ms:number;usage:unknown;error:string|null}
export interface Run {id:string;model_id:string;model:string;is_mock:boolean;status:string;created_at:string;total:number;correct:number;accuracy:number;avg_ms:number;results?:Result[]}
export const levels:Level[]=['easy','medium','hard','expert']
export const categories:Category[]=['object','spatial','route','obstacle','connectivity','multistep']
export const label=(s:string)=>s==='multistep'?'Multi-step':s.charAt(0).toUpperCase()+s.slice(1)

