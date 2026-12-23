import {BarChart,Bar,XAxis,YAxis,CartesianGrid,Tooltip,ResponsiveContainer,Cell,AreaChart,Area} from 'recharts'
import {label,NamedMetrics} from './types'
const tooltip={background:'#142239',border:'1px solid #344761',borderRadius:10,color:'#e4edff',fontSize:12}
const colors=['#528cff','#48b8ed','#51cdb5','#8c80fa','#e3ac64','#6c9bdb']
export function CategoryChart({data}:{data:NamedMetrics[]}){
 const rows=data.map(x=>({...x,name:label(x.name)}))
 return rows.length?<div className="chartBox"><ResponsiveContainer width="100%" height="100%"><BarChart data={rows} layout="vertical" margin={{left:6,right:30,top:4,bottom:0}} barSize={15}>
 <CartesianGrid stroke="#24334b" horizontal={false} strokeDasharray="3 4"/><XAxis type="number" domain={[0,100]} tickFormatter={v=>v+'%'} stroke="#8192ad" fontSize={11} axisLine={false} tickLine={false}/>
 <YAxis type="category" dataKey="name" width={91} stroke="#a5b5cc" fontSize={12} axisLine={false} tickLine={false}/>
 <Tooltip contentStyle={tooltip} formatter={v=>[v+'%','Accuracy']} cursor={{fill:'#1c2c45'}}/>
 <Bar dataKey="accuracy" radius={[0,5,5,0]}>{rows.map((_,i)=><Cell key={i} fill={colors[i%colors.length]}/>)}</Bar>
 </BarChart></ResponsiveContainer></div>:<div className="chartEmpty">No scored results for this filter.</div>
}
export function DifficultyChart({data}:{data:NamedMetrics[]}){
 const rows=['easy','medium','hard','expert'].map(name=>({name:label(name),accuracy:data.find(x=>x.name===name)?.accuracy??0}))
 return data.length?<div className="chartBox"><ResponsiveContainer width="100%" height="100%"><AreaChart data={rows} margin={{left:0,right:12,top:14,bottom:4}}>
 <defs><linearGradient id="areaFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#4c8eff" stopOpacity={0.48}/><stop offset="100%" stopColor="#4c8eff" stopOpacity={0.02}/></linearGradient></defs>
 <CartesianGrid stroke="#26364e" strokeDasharray="3 4" vertical={false}/><XAxis dataKey="name" stroke="#9baac2" axisLine={false} tickLine={false} fontSize={11}/>
 <YAxis domain={[0,100]} ticks={[0,25,50,75,100]} tickFormatter={v=>v+'%'} width={40} stroke="#8192ad" axisLine={false} tickLine={false} fontSize={10}/>
 <Tooltip contentStyle={tooltip} formatter={v=>[v+'%','Accuracy']}/><Area type="monotone" dataKey="accuracy" stroke="#5895ff" strokeWidth={2.5} fill="url(#areaFill)" dot={{fill:'#78a8ff',r:4,stroke:'#15233a',strokeWidth:2}}/>
 </AreaChart></ResponsiveContainer></div>:<div className="chartEmpty">No scored results for this filter.</div>
}

