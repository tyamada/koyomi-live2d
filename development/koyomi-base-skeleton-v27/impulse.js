const m=require('./skeleton.json'),make=require('./live.js'),inverse=require('./forces.js')(m),fs=require('fs'),assert=require('assert/strict')
const table=['seed,tick,static,dynamic,mu,normal,heel,warning']
for(let seed of [743,91,2026,4171]){
 let n=seed,rand=()=>((n=Math.imul(n,1664525)+1013904223>>>0)/4294967296),s=make(m),rows=[]
 function add(a){
 const heel=Math.max(...['.R','.L'].map(k=>Math.hypot(...a.p['Heel'+k].map((v,i)=>rows.length?v-rows[0].p["Heel"+k][i]:0))))
 rows.push({p:a.p,g:a.ground,t:0,heel,warning:s.warning})
 }
 add(s.current)
 for(let j=0;j<8;j++){
 s.axes.forEach((a,i)=>s.target[i]=a.min+(a.max-a.min)*(j%2?Math.round(rand()):rand()))
 for(let i=0;i<40;i++)add(s.tick())
 }
 s.target.fill(0)
 for(let i=0;i<200;i++)add(s.tick())
 assert(s.current.q.every(v=>!v)&&!s.balancing)
 const r=inverse(rows,60,1.75)
 for(const a of r){
 const {heel,warning}=rows[a.i]
 table.push([seed,a.i,a.static,a.margin,a.mu,a.n,heel,warning].join(','))
 assert(!warning&&heel<1e-7&&a.static>0&&a.margin>0&&a.mu<.2&&a.n>0,table.at(-1))
 }
 console.log(seed,Math.min(...r.map(a=>a.margin)),Math.max(...r.map(a=>a.mu)),Math.min(...r.map(a=>a.static)))
}
fs.writeFileSync('impulse.csv',table.join('\n')+'\n')
