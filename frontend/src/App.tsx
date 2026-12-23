import {useEffect,useState,useCallback,ReactNode} from 'react'
import {LayoutDashboard,ScanLine,LibraryBig,FlaskConical,GitCompareArrows,ChartNoAxesCombined,History,Settings,PanelLeftClose,Menu,ArrowUpRight,Plus,Download,Layers3,FileQuestion,Activity,Target,Clock3,CheckCircle2,ChevronRight,AlertCircle,LoaderCircle,Bookmark,Trash2,RefreshCw,Play,FileText,Grid2X2,SlidersHorizontal, X, Sparkles, Database,ExternalLink, LucideIcon} from 'lucide-react'
import {api,post,query} from './api'
import {Analytics,Challenge,Model,Run,Level,levels,categories,label} from './types'
import {BrandMark,Blueprint} from './Blueprint'
import {CategoryChart,DifficultyChart} from './Charts'

type Page='welcome'|'dashboard'|'generate'|'library'|'evaluate'|'compare'|'analytics'|'history'|'settings'
const nav:{title:string;items:{id:Page;name:string;icon:LucideIcon}[]}[]=[
 {title:'WORKSPACE',items:[{id:'dashboard',name:'Dashboard',icon:LayoutDashboard},{id:'generate',name:'Generate challenges',icon:ScanLine},{id:'library',name:'Challenge library',icon:LibraryBig}]},
 {title:'EVALUATION',items:[{id:'evaluate',name:'Model evaluation',icon:FlaskConical},{id:'compare',name:'Model comparison',icon:GitCompareArrows},{id:'analytics',name:'Analytics',icon:ChartNoAxesCombined},{id:'history',name:'Evaluation history',icon:History}]}
]
const names:Record<Page,string>={welcome:'Welcome',dashboard:'Dashboard',generate:'Generate challenges',library:'Challenge library',evaluate:'Model evaluation',compare:'Model comparison',analytics:'Analytics',history:'Evaluation history',settings:'Settings'}
function current():Page{const id=location.hash.slice(1) as Page;return id in names?id:'dashboard'}
const go=(p:Page)=>{location.hash=p}
const fmt=(v:unknown)=>Array.isArray(v)?v.join(' → '):String(v??'—')
const date=(s:string)=>new Date(s.endsWith('Z')||s.includes('+')?s:s+'Z').toLocaleString(undefined,{month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'})
function Button({children,onClick,variant='primary',disabled=false}:{children:ReactNode;onClick?:()=>void;variant?:string;disabled?:boolean}){return <button className={'btn '+variant} onClick={onClick} disabled={disabled}>{children}</button>}
function Pill({children,tone='blue'}:{children:ReactNode;tone?:string}){return <span className={'pill '+tone}>{children}</span>}
function Heading({eyebrow,title,description,action}:{eyebrow:string;title:string;description:string;action?:ReactNode}){return <div className="pageHeading"><div><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p></div>{action}</div>}
function Panel({title,sub,children,extra}:{title:string;sub?:string;children:ReactNode;extra?:ReactNode}){return <section className="panel"><div className="panelHead"><div><h2>{title}</h2>{sub&&<p>{sub}</p>}</div>{extra}</div>{children}</section>}
function Modal({title,children,onClose}:{title:string;children:ReactNode;onClose:()=>void}){
 useEffect(()=>{const fn=(e:KeyboardEvent)=>{if(e.key==='Escape')onClose()};window.addEventListener('keydown',fn);return()=>window.removeEventListener('keydown',fn)},[onClose])
 return <div className="overlay" onMouseDown={onClose}><div className="modal" role="dialog" aria-modal="true" aria-label={title} onMouseDown={e=>e.stopPropagation()}><div className="modalHead"><h2>{title}</h2><button className="iconBtn" onClick={onClose} aria-label="Close"><X size={19}/></button></div>{children}</div></div>
}
export default function App(){
 const [page,setPage]=useState<Page>(current),[stats,setStats]=useState<Analytics|null>(null),[challenges,setChallenges]=useState<Challenge[]>([]),[models,setModels]=useState<Model[]>([]),[runs,setRuns]=useState<Run[]>([])
 const [loading,setLoading]=useState(true),[error,setError]=useState(''),[toast,setToast]=useState(''),[menu,setMenu]=useState(false),[preview,setPreview]=useState<Challenge|null>(null),[runDetail,setRunDetail]=useState<Run|null>(null),[busy,setBusy]=useState(false)
 const notify=(s:string)=>{setToast(s);window.setTimeout(()=>setToast(''),4500)}
 const refresh=useCallback(async()=>{try{const [s,c,m,r]=await Promise.all([api<Analytics>('/analytics'),api<Challenge[]>('/challenges'),api<Model[]>('/models'),api<Run[]>('/evaluations')]);setStats(s);setChallenges(c);setModels(m);setRuns(r);setError('')}catch(e){setError((e as Error).message)}finally{setLoading(false)}},[])
 useEffect(()=>{refresh();const fn=()=>{setPage(current());setMenu(false)};window.addEventListener('hashchange',fn);return()=>window.removeEventListener('hashchange',fn)},[refresh])
 async function act(fn:()=>Promise<void>){setBusy(true);try{await fn()}catch(e){notify((e as Error).message)}finally{setBusy(false)}}
 async function showRun(id:string){await act(async()=>setRunDetail(await api<Run>('/evaluations/'+id)))}
 async function save(c:Challenge){await act(async()=>{const updated=await api<Challenge>('/challenges/'+c.id,{method:'PATCH',body:JSON.stringify({saved:!c.saved})});setPreview(p=>p?.id===c.id?updated:p);await refresh();notify(updated.saved?'Challenge saved':'Removed from saved challenges')})}
 async function remove(c:Challenge){if(!confirm('Delete this challenge? Existing evaluation records will be retained.'))return;await act(async()=>{await api('/challenges/'+c.id,{method:'DELETE'});setPreview(null);await refresh();notify('Challenge deleted')})}
 async function regenerate(c:Challenge){await act(async()=>{const n=await post<Challenge>('/challenges/'+c.id+'/questions/regenerate');setPreview(n);await refresh();notify('New questions generated and verified')})}
 async function verify(c:Challenge){await act(async()=>{const v=await post<{valid:boolean}>('/challenges/'+c.id+'/verify');notify(v.valid?'All reference answers verified':'Verification failed')})}
 const navigate=(p:Page)=>{go(p);setMenu(false)}
 return <div className="shell">
  {menu&&<div className="scrim" onClick={()=>setMenu(false)}/>}
  <aside className={'sidebar '+(menu?'open':'')}>
   <button className="brand" onClick={()=>navigate('welcome')}><span className="brandIcon"><BrandMark/></span><span><strong>GRIDSIGHT <i>AI</i></strong><small>Visual reasoning platform</small></span></button>
   <div className="sideDivider"/>
   <nav>{nav.map(g=><div className="navGroup" key={g.title}><div className="navLabel">{g.title}</div>{g.items.map(({id,name,icon:Icon})=><button key={id} className={'navItem '+(page===id?'active':'')} onClick={()=>navigate(id)}><Icon size={19} strokeWidth={1.8}/><span>{name}</span>{page===id&&<span className="activeDot"/>}</button>)}</div>)}</nav>
   <div className="sideBottom"><button className={'navItem '+(page==='settings'?'active':'')} onClick={()=>navigate('settings')}><Settings size={19}/>Settings</button><div className="workspace"><div className="workspaceIcon"><Grid2X2 size={18}/></div><div><strong>Local workspace</strong><small>GRIDSIGHT AI</small></div><span className="statusDot"/></div></div>
  </aside>
  <div className="content"><header className="topbar"><div className="crumb"><button className="iconBtn mobileMenu" onClick={()=>setMenu(!menu)} aria-label="Open navigation"><Menu size={20}/></button><span>Workspace</span><ChevronRight size={15}/><strong>{names[page]}</strong></div><div className="connection"><span className={'statusDot '+(error?'bad':'')}/>{loading?'Connecting':error?'Offline':'System online'}</div></header>
   <main>
   {loading?<div className="loading"><LoaderCircle className="spin"/> Connecting to workspace</div>:error?<div className="errorBox"><AlertCircle/> {error} <Button onClick={refresh}>Retry</Button></div>:stats&&<>
    {(page==='dashboard'||page==='welcome')&&<Dashboard stats={stats} runs={runs} welcome={page==='welcome'} openRun={showRun}/>}
    {page==='generate'&&<Generate busy={busy} act={act} refresh={refresh} notify={notify} preview={setPreview}/>}
    {page==='library'&&<Library challenges={challenges} preview={setPreview} save={save} remove={remove} busy={busy}/>}
    {page==='evaluate'&&<Evaluate challenges={challenges} models={models} busy={busy} act={act} refresh={refresh} notify={notify} openRun={setRunDetail}/>}
    {(page==='analytics'||page==='compare')&&<AnalyticsPage compare={page==='compare'} models={models}/>}
    {page==='history'&&<><Heading eyebrow="EVALUATION LOG" title="Evaluation history" description="Inspect responses, verified answers, and scoring for each run."/><Panel title="All evaluation runs" sub={runs.length+' recorded runs'}><RunTable runs={runs} openRun={showRun}/></Panel></>}
    {page==='settings'&&<><Heading eyebrow="WORKSPACE CONFIGURATION" title="Settings" description="Provider availability and local workspace configuration."/><Panel title="Model providers" sub="Credentials are configured in the backend environment.">{models.map(m=><div className="settingRow" key={m.id}><div><strong>{m.name}</strong><p>{m.is_mock?'Deterministic simulation for workflow testing.':'Live vision provider · OpenAI'}</p></div><Pill tone={m.configured?'green':'amber'}>{m.configured?'Configured':'Key required'}</Pill></div>)}</Panel><Panel title="Configuration" sub="Edit .env in the project root and restart the backend."><pre>OPENAI_API_KEY=your_key_here{ '\n' }OPENAI_VISION_MODEL=gpt-4o-mini</pre><p className="muted">API keys are never displayed in this interface.</p><a className="textLink" href="/docs" target="_blank" rel="noreferrer">Open API documentation <ExternalLink size={14}/></a></Panel></>}
   </>}
   </main>
  </div>
  {preview&&<Modal title="Challenge preview" onClose={()=>setPreview(null)}><div className="previewMeta"><Pill>{label(preview.difficulty)}</Pill><span>Seed {preview.seed}</span></div><img className="planImage" src={preview.image_url} alt="Generated evacuation floor plan"/><div className="modalActions"><Button variant="secondary" disabled={busy} onClick={()=>verify(preview)}><CheckCircle2 size={16}/> Verify answers</Button><Button variant="secondary" disabled={busy} onClick={()=>regenerate(preview)}><RefreshCw size={16}/> New questions</Button><Button variant="secondary" disabled={busy} onClick={()=>save(preview)}><Bookmark size={16}/> {preview.saved?'Unsave':'Save'}</Button><Button variant="danger" disabled={busy} onClick={()=>remove(preview)}><Trash2 size={16}/> Delete</Button></div><h3>Verified questions</h3>{preview.questions.map(q=><div className="question" key={q.id}><Pill>{label(q.category)}</Pill><strong>{q.text}</strong><div className="answer">Answer · {fmt(q.answer)}</div><small>{q.method}</small></div>)}</Modal>}
  {runDetail&&<Modal title="Evaluation details" onClose={()=>setRunDetail(null)}><div className="previewMeta"><Pill tone={runDetail.is_mock?'amber':'green'}>{runDetail.is_mock?'Mock simulation':'Live model'}</Pill><strong>{runDetail.model}</strong><span>{runDetail.accuracy}% accuracy</span></div>{runDetail.results?.map((r,i)=><div className="question" key={i}><Pill tone={r.status==='error'?'amber':r.correct?'green':'red'}>{r.status==='error'?'Error':r.correct?'Correct':'Incorrect'}</Pill><strong>{r.question}</strong><div className="answer">Expected · {fmt(r.expected)}</div><div className="muted">Response · {fmt(r.response)}</div><small>{r.latency_ms} ms {r.error&&' · '+r.error}</small></div>)}</Modal>}
  {toast&&<div className="toast" role="status"><CheckCircle2 size={17}/>{toast}</div>}
 </div>
}
function Dashboard({stats,runs,welcome,openRun}:{stats:Analytics;runs:Run[];welcome:boolean;openRun:(id:string)=>void}){
 const mock=stats.models.some(m=>m.is_mock)
 const metrics=[{name:'Generated images',value:stats.images,icon:Layers3,tone:'blue',sub:'Visual scenes'},{name:'Visual questions',value:stats.questions,icon:FileQuestion,tone:'violet',sub:'Verified tasks'},{name:'Evaluation runs',value:stats.runs,icon:Activity,tone:'cyan',sub:'Recorded runs'},{name:'Overall accuracy',value:stats.overall.total?stats.overall.accuracy+'%':'—',icon:Target,tone:'green',sub:mock?'Includes mock results':'Scored responses'}]
 return <><Heading eyebrow={welcome?'GRIDSIGHT AI':'BENCHMARK WORKSPACE'} title={welcome?'Visual reasoning, measured.':'Benchmark overview'} description={welcome?'Generate. Challenge. Evaluate. Understand.':'Monitor your visual reasoning benchmark activity and performance.'} action={<a className="btn secondary" href="/api/reports/pdf"><Download size={16}/> Export report</a>}/>
 <section className="hero"><div className="heroText"><div className="heroTag"><span/> VISUAL TASK FACTORY</div><h2>From scene to score.</h2><p>Generate synthetic floor plans, verify reasoning tasks, and evaluate vision models in one workspace.</p><Button onClick={()=>go('generate')}><Plus size={17}/> Generate challenge</Button></div><Blueprint/></section>
 <div className="metrics">{metrics.map(({name,value,icon:Icon,tone,sub})=><div className="metric" key={name}><div className={'metricIcon '+tone}><Icon size={20}/></div><div className="metricName">{name}</div><div className="metricValue">{typeof value==='number'?value.toLocaleString():value}</div><small>{sub}</small></div>)}</div>
 <div className="chartGrid"><Panel title="Accuracy by category" sub="Scored responses across reasoning tasks" extra={<span className="chartBadge">Accuracy</span>}><CategoryChart data={stats.categories}/></Panel><Panel title="Accuracy by difficulty" sub="Performance across task levels"><DifficultyChart data={stats.difficulties}/></Panel></div>
 <Panel title="Recent evaluations" sub="Latest recorded benchmark runs" extra={<button className="textLink" onClick={()=>go('history')}>View history <ChevronRight size={15}/></button>}><RunTable runs={runs.slice(0,5)} openRun={openRun}/></Panel>
 {mock&&<p className="footnote">Mock simulations are included in these metrics. Filter by model in Analytics for live-only results.</p>}</>
}
function RunTable({runs,openRun}:{runs:Run[];openRun:(id:string)=>void}){return runs.length?<div className="tableWrap"><table><thead><tr><th>Model</th><th>Run date</th><th>Tasks</th><th>Accuracy</th><th>Status</th><th/></tr></thead><tbody>{runs.map(r=><tr key={r.id}><td><strong>{r.model}</strong> {r.is_mock&&<Pill tone="amber">Mock</Pill>}</td><td>{date(r.created_at)}</td><td>{r.total}</td><td>{r.accuracy}%</td><td><Pill tone={r.status==='completed'?'green':'amber'}>{label(r.status)}</Pill></td><td><button className="iconBtn" onClick={()=>openRun(r.id)} aria-label="View run"><ArrowUpRight size={17}/></button></td></tr>)}</tbody></table></div>:<div className="chartEmpty">No evaluation runs yet. <button className="textLink" onClick={()=>go('evaluate')}>Run an evaluation</button></div>}

type ActionProps={busy:boolean;act:(fn:()=>Promise<void>)=>Promise<void>;refresh:()=>Promise<void>;notify:(s:string)=>void}
function Generate({busy,act,refresh,notify,preview}:ActionProps&{preview:(c:Challenge)=>void}){
 const [level,setLevel]=useState<Level>('medium'),[seed,setSeed]=useState(''),[count,setCount]=useState(20)
 function generate(){act(async()=>{const c=await post<Challenge>('/challenges',{difficulty:level,seed:seed===''?null:Number(seed)});await refresh();preview(c);notify('Challenge generated and verified')})}
 function dataset(){act(async()=>{const d=await post<{questions:number}>('/datasets',{count,seed:seed===''?1000:Number(seed)});await refresh();notify(d.questions+' verified tasks generated')})}
 return <><Heading eyebrow="VISUAL TASK FACTORY" title="Generate challenges" description="Create reproducible floor plans and independently verified reasoning tasks."/>
 <div className="formGrid"><Panel title="Single challenge" sub="Each scene includes six reasoning questions.">
 <label>Difficulty<select value={level} onChange={e=>setLevel(e.target.value as Level)}>{levels.map(l=><option key={l} value={l}>{label(l)}</option>)}</select></label>
 <label>Random seed <span className="muted">Optional</span><input type="number" min="0" max="2147483647" placeholder="Random seed" value={seed} onChange={e=>setSeed(e.target.value)}/></label>
 <Button disabled={busy||!validSeed(seed)} onClick={generate}>{busy?<LoaderCircle className="spin" size={16}/>:<Sparkles size={16}/>} Generate challenge</Button></Panel>
 <Panel title="Benchmark dataset" sub="Generate a balanced collection across all four difficulty levels.">
 <label>Number of scenes<input type="number" min="1" max="100" value={count} onChange={e=>setCount(Number(e.target.value))}/></label>
 <p className="muted">Uses the seed above, or 1000 if left blank. Each scene produces six tasks.</p>
 <Button variant="secondary" disabled={busy||!validSeed(seed)||!Number.isInteger(count)||count<1||count>100} onClick={dataset}><Database size={16}/> Generate dataset</Button></Panel></div></>
}
function validSeed(s:string){return s===''||Number.isInteger(Number(s))&&Number(s)>=0&&Number(s)<=2147483000}
function Library({challenges,preview,save,remove,busy}:{challenges:Challenge[];preview:(c:Challenge)=>void;save:(c:Challenge)=>void;remove:(c:Challenge)=>void;busy:boolean}){
 const [level,setLevel]=useState(''),[saved,setSaved]=useState(false)
 const rows=challenges.filter(c=>(!level||c.difficulty===level)&&(!saved||c.saved))
 return <><Heading eyebrow="SCENE COLLECTION" title="Challenge library" description="Browse generated scenes, verified questions, and reference answers." action={<Button onClick={()=>go('generate')}><Plus size={16}/> Generate</Button>}/>
 <div className="filters"><select value={level} onChange={e=>setLevel(e.target.value)}><option value="">All difficulties</option>{levels.map(l=><option key={l} value={l}>{label(l)}</option>)}</select><label className="checkLabel"><input type="checkbox" checked={saved} onChange={e=>setSaved(e.target.checked)}/> Saved only</label><span className="muted">{rows.length} challenges</span></div>
 <div className="libraryGrid">{rows.map(c=><article className="sceneCard" key={c.id}><button className="imageButton" onClick={()=>preview(c)}><img src={c.image_url} alt={'Floor plan seed '+c.seed}/></button><div className="sceneBody"><div className="sceneTitle"><strong>Scene {c.seed}</strong><Pill>{label(c.difficulty)}</Pill></div><p>{c.questions.length} verified questions</p><div className="modalActions"><Button variant="secondary" onClick={()=>preview(c)}>Preview <ArrowUpRight size={14}/></Button><button className="iconBtn" disabled={busy} onClick={()=>save(c)} aria-label={c.saved?'Unsave':'Save'}><Bookmark size={17} fill={c.saved?'currentColor':'none'}/></button><button className="iconBtn" disabled={busy} onClick={()=>remove(c)} aria-label="Delete"><Trash2 size={17}/></button></div></div></article>)}</div>
 {!rows.length&&<div className="chartEmpty">No matching challenges.</div>}</>
}
function Evaluate({challenges,models,busy,act,refresh,notify,openRun}:ActionProps&{challenges:Challenge[];models:Model[];openRun:(r:Run)=>void}){
 const [selected,setSelected]=useState<string[]>([]),[model,setModel]=useState('mock')
 const selectedModel=models.find(m=>m.id===model)
 function toggle(id:string){setSelected(old=>old.includes(id)?old.filter(x=>x!==id):[...old,id])}
 function run(){act(async()=>{const r=await post<Run>('/evaluations',{challenge_ids:selected,model_id:model});await refresh();openRun(r);notify('Evaluation '+r.status)})}
 return <><Heading eyebrow="MODEL WORKBENCH" title="Model evaluation" description="Select a provider and scenes to score model responses against verified answers."/>
 <div className="formGrid"><Panel title="Provider" sub="Live models require a configured API key."><label>Model<select value={model} onChange={e=>setModel(e.target.value)}>{models.map(m=><option key={m.id} value={m.id}>{m.name}{m.is_mock?' · Mock':''}</option>)}</select></label>
 <p className="muted">{selectedModel?.is_mock?'Mock responses simulate scoring and do not measure AI performance.':selectedModel?.configured?'Live requests may incur provider charges.':'Set OPENAI_API_KEY in .env and restart the backend for live evaluation.'}</p>
 <Button disabled={busy||!selected.length||!selectedModel?.configured} onClick={run}>{busy?<LoaderCircle className="spin" size={16}/>:<Play size={16}/>} Run evaluation</Button></Panel>
 <Panel title="Select challenges" sub={selected.length+' selected · '+selected.length*6+' tasks'}>
 <div className="selectionTools"><button className="textLink" onClick={()=>setSelected(challenges.slice(0,100).map(c=>c.id))}>Select all</button><button className="textLink" onClick={()=>setSelected([])}>Clear</button></div>
 <div className="selectionList">{challenges.map(c=><label className="checkLabel" key={c.id}><input type="checkbox" checked={selected.includes(c.id)} onChange={()=>toggle(c.id)}/> Scene {c.seed} <Pill>{label(c.difficulty)}</Pill></label>)}</div>
 {!challenges.length&&<p className="muted">Generate a challenge first.</p>}</Panel></div></>
}
function AnalyticsPage({compare,models}:{compare:boolean;models:Model[]}){
 const [filters,setFilters]=useState<Record<string,string>>({model:'',category:'',difficulty:'',start:'',end:'',status:''}),[data,setData]=useState<Analytics|null>(null),[error,setError]=useState('')
 const qs=query(filters)
 useEffect(()=>{let active=true;api<Analytics>('/analytics'+qs).then(d=>{if(active){setData(d);setError('')}}).catch(e=>{if(active)setError(e.message)});return()=>{active=false}},[qs])
 const change=(k:string,v:string)=>setFilters(f=>({...f,[k]:v}))
 return <><Heading eyebrow="BENCHMARK INTELLIGENCE" title={compare?'Model comparison':'Analytics'} description="Explore recorded performance with filters and downloadable reports."
 action={<div className="modalActions"><a className="btn secondary" href={'/api/reports/csv'+qs}><Download size={16}/> CSV</a><a className="btn secondary" href={'/api/reports/pdf'+qs}><FileText size={16}/> PDF</a></div>}/>
 <div className="filters"><SlidersHorizontal size={17}/><select value={filters.model} onChange={e=>change('model',e.target.value)}><option value="">All models</option>{models.map(m=><option key={m.id} value={m.id}>{m.name}</option>)}</select>
 <select value={filters.category} onChange={e=>change('category',e.target.value)}><option value="">All categories</option>{categories.map(c=><option key={c} value={c}>{label(c)}</option>)}</select>
 <select value={filters.difficulty} onChange={e=>change('difficulty',e.target.value)}><option value="">All difficulties</option>{levels.map(l=><option key={l} value={l}>{label(l)}</option>)}</select>
 <select value={filters.status} onChange={e=>change('status',e.target.value)}><option value="">All statuses</option><option value="completed">Completed</option><option value="error">Error</option></select>
 <label className="dateField">From<input type="date" value={filters.start} onChange={e=>change('start',e.target.value)}/></label><label className="dateField">To<input type="date" value={filters.end} onChange={e=>change('end',e.target.value)}/></label>
 <button className="textLink" onClick={()=>setFilters({model:'',category:'',difficulty:'',start:'',end:'',status:''})}>Reset</button></div>
 {error?<div className="errorBox">{error}</div>:!data?<div className="loading"><LoaderCircle className="spin"/> Loading analytics</div>:<>
 <div className="metrics compact">{[{n:'Responses',v:data.overall.total},{n:'Accuracy',v:data.overall.accuracy+'%'},{n:'Average latency',v:data.overall.avg_ms+' ms'},{n:'Request errors',v:data.overall.errors}].map(x=><div className="metric" key={x.n}><div className="metricName">{x.n}</div><div className="metricValue">{x.v}</div></div>)}</div>
 {compare?<Panel title="Model results" sub="Accuracy excludes request errors."><div className="tableWrap"><table><thead><tr><th>Model</th><th>Responses</th><th>Accuracy</th><th>Latency</th><th>Errors</th></tr></thead><tbody>{data.models.map(m=><tr key={m.id}><td>{m.name} {m.is_mock&&<Pill tone="amber">Mock</Pill>}</td><td>{m.total}</td><td>{m.accuracy}%</td><td>{m.avg_ms} ms</td><td>{m.errors}</td></tr>)}</tbody></table></div>{!data.models.length&&<p className="muted">No matching results.</p>}</Panel>:
 <div className="chartGrid"><Panel title="Accuracy by category"><CategoryChart data={data.categories}/></Panel><Panel title="Accuracy by difficulty"><DifficultyChart data={data.difficulties}/></Panel></div>}
 <Panel title="Failure analysis" sub="Incorrect responses and request errors by category.">{data.failures.length?data.failures.map(f=><div className="settingRow" key={f.name}><strong>{label(f.name)}</strong><Pill tone="red">{f.count} failures</Pill></div>):<p className="muted">No failures recorded for these filters.</p>}</Panel>
 <p className="footnote">Mock results are simulations. Accuracy excludes request errors.</p></>}
 </>
}

