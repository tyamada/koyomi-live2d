// Compare full-precision estimates against the same motions before rounding.
const fs=require('fs'), assert=require('node:assert/strict')
const m=require('./skeleton.json'),inspect=require('./forces.js')(m)
const versions=[28,29,30].map(v=>require(v===30?'./live.js':(process.argv[1+v-27]||'../koyomi-base-skeleton-v'+v+'/live.js'))(m))
function evaluate(s){
 const cache=new Map()
 function at(t){
  if(!cache.has(t)){
   const f=s.fk(s.stance('着座',t)),g=s.contact(f,'着座',true)
   const p=Object.fromEntries(Object.entries(f.p).map(([k,v])=>[k,v.map((a,i)=>a+g.off[i])]))
   cache.set(t,{p,g,t})
  }
  return cache.get(t)
 }
 const a=Array.from({length:229},(_,i)=>at(i/228))
 const cycle=[...a,...Array(30).fill(a.at(-1)),...a.slice(0,-1).reverse()]
 const results=[]
 function add(key,series){
  results.push([key,Math.min(...series.map(x=>x.margin)),Math.max(...series.map(x=>x.mu))])
 }
 for(let d of [1,-1])for(let cut=1;cut<228;cut++){
  let t=d===1?0:1,v=0,rows=[at(t)]
  for(let i=0;i<cut+456;i++){
   ;[t,v]=s.seatPhase(t,i<cut?d:-d,v)
   rows.push(at(t))
   if(i>=cut&&t===(d===1?0:1))break
  }
  add(d+'/'+cut,inspect(rows,60,1.75))
 }
 for(let h of [1.45,1.6,1.75])for(let share of [.45,.55,.65])for(let hz of [30,60,72,90])
  add([h,share,hz].join('/'),inspect(cycle,hz,h,share))
 return results
}
const [a,b,c]=versions.map(evaluate)
const lines=['case,margin28,margin29,margin30,mu28,mu29,mu30']
c.forEach(([key,x,y],i)=>{
 assert(a[i][0]===key&&b[i][0]===key)
 lines.push([key,a[i][1],b[i][1],x,a[i][2],b[i][2],y].join(','))
})
fs.writeFileSync('precision.csv',lines.join('\n')+'\n')
