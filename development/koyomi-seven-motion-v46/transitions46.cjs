const {stream,pairs}=require(process.argv[2] || './runtime46.cjs')
const {gap,norm3}=require('./solid.js')
const assert=require('node:assert/strict')
console.log('trigger,command,to,min_gap,max_step,max_delta,after154')
for(const milestone of [...new Set([...require('./control46.json').steps,130])].sort((a,b)=>a-b)){
 for(const cut of [milestone-1,milestone,milestone+1]){
  for(const dest of [0,1,2]){
   const old=stream(1,0),other=stream(0,0)
   let min=Infinity,step=0,delta=0,after=0,w,v
   for(let k=0;k<=cut+310;k++){
    const cmd=k===cut?dest:null
    const x=old.next(cmd),y=other.next(cmd)
    if(k>=cut+154){
     for(let j=0;j<x.shapes.length;j++)for(const end of ['a','b']){
      after=Math.max(after,norm3(x.shapes[j][end],y.shapes[j][end]))
     }
    }
    if(k>=cut)for(const [a,b] of pairs)min=Math.min(min,gap(x.shapes[a],x.shapes[b]))
    if(w){
     const vel=x.p.Rw.map((a,i)=>a-w[i])
     if(k>=cut){step=Math.max(step,norm3(x.p.Rw,w));delta=Math.max(delta,norm3(v,vel))}
     v=vel
    }
    w=x.p.Rw
   }
   console.log([milestone,cut,dest,min,step,delta,after].join())
   assert(after===0)
  }
 }
}
