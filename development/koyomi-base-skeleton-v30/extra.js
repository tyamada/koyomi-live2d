const m=require('./skeleton.json'),make=require('./live.js'),fs=require('fs')
const rows=['seed,interval,mean29,mean30,peak29,peak30,planted_outside,planted_mean30']
for(let seed of [91,2026,4171]){
 let n=seed,rand=()=>((n=Math.imul(n,1664525)+1013904223>>>0)/4294967296)
 const a=require(process.argv[2]||'../koyomi-base-skeleton-v29/live.js')(m),b=make(m),c=make(m)
 c.planted=true
 for(let j=0;j<8;j++){
 b.axes.forEach((v,i)=>b.target[i]=v.min+(v.max-v.min)*(j%2?Math.round(rand()):rand()))
 c.target.set(b.target);a.target.set(b.target)
 let out=0
 for(let i=0;i<40;i++){a.tick();b.tick();if(!(c.tick().ground.margin>=0))out++}
 const e=s=>s.current.q.map((v,i)=>Math.abs(v-s.target[i]))
 let avg=s=>e(s).reduce((u,v)=>u+v,0)/104
 rows.push([seed,j+1,avg(a),avg(b),Math.max(...e(a)),Math.max(...e(b)),out,avg(c)].join(','))
 }
}
fs.writeFileSync('additional.csv',rows.join('\n')+'\n')
