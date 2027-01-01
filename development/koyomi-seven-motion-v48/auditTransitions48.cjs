const fs=require('node:fs'),assert=require('node:assert/strict')
const [a,b,c]=process.argv.slice(2,5).map(p=>require(p)),d=require('./runtime48.cjs')
const rows=name=>fs.readFileSync(name,'utf8').trim().split('\n').slice(1).map(s=>s.split(',').map(Number))
const old=rows(process.argv[5]),prev=rows(process.argv[6]),next=rows('transitions48.csv')
console.log('cut,to,step45,step47,step48,delta45,delta47,delta48,peak_step_age,peak_delta_age,depth47,depth48')
for(let i=0;i<next.length;i++){
 const r=next[i],cut=r[1],dest=r[2],streams=[a,c,d].map(m=>m.stream(1,0))
 assert.deepEqual(r.slice(0,3),old[i].slice(0,3))
 assert.deepEqual(r.slice(0,3),prev[i].slice(0,3))
 let u,v,maxS=0,maxA=0,ts,ta,e=0,f=0
 for(let t=0;t<=cut+310;t++){
  const [p,q,z]=streams.map(s=>s.next(t===cut?dest:null))
  const w=z.p.Rw
  if(z.explain>=1-1e-12){
   e=Math.max(e,Math.abs(p.p.Rw[2]-q.p.Rw[2]))
   f=Math.max(f,Math.abs(p.p.Rw[2]-w[2]))
  }
  if(u){
   const g=w.map((x,j)=>x-u[j])
   if(t>=cut){
    const s=Math.hypot(...g),h=Math.hypot(...g.map((x,j)=>x-v[j]))
    if(s>maxS){maxS=s;ts=t-cut}
    if(h>maxA){maxA=h;ta=t-cut}
   }
   v=g
  }
  u=w
 }
 assert(Math.abs(maxS-r[4])<1e-10 && Math.abs(maxA-r[5])<1e-10 && r[6]===0)
 console.log([cut,dest,old[i][4],prev[i][4],maxS,old[i][5],prev[i][5],maxA,ts,ta,e,f].join())
}
