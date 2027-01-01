// Reachable upper bound for a common additive depth curve with fixed X,Y.
// Sum the maximum positive speed, constrained by the available acceleration.
const {playback,stream}=require('./runtime47.cjs'),fs=require('fs')
const table=path=>fs.readFileSync(path,'utf8').trim().split('\n').slice(1).map(l=>l.split(',').map(Number))
const {steps,pulse}=require('./control47.json')
const holds=Array(304).fill(0)
steps.forEach((t,j)=>pulse[j].forEach((v,k)=>{if(t+k+1<304)holds[t+k+1]+=v}))
const sub=(x,y)=>x.map((v,j)=>v-y[j])
const cap=(r,d)=>Math.sqrt(Math.max(0,(r+1e-9)**2-d[0]**2-d[1]**2))-d[2]
const samples=[...require('./cases34.cjs'),...require('./cases36.cjs'),...require('./cases38.cjs')]
const upper=Array(303).fill(Infinity),acc=upper.slice(),back=upper.slice()
function apply(path,sv,sa,pre){
 let v=pre
 for(let t=1;t<=302;t++){
  const w=sub(path[t],path[t-1])
  if(sv[t])upper[t]=Math.min(upper[t],cap(sv[t],w))
  if(v&&sa[t]){
   const a=sub(w,v)
   acc[t]=Math.min(acc[t],cap(sa[t],a))
   back[t]=Math.min(back[t],cap(sa[t],a.map(x=>-x)))
  }
  v=w
 }
}
function report(label){
 // Exact matching at 154 and 155 requires zero first difference at 155.
 const a=upper.slice();a[1]=Math.min(a[1],acc[1]);a[155]=0
 for(let i=2;i<=302;i++)a[i]=Math.min(a[i],a[i-1]+acc[i])
 for(let i=301;i>0;i--)a[i]=Math.min(a[i],a[i+1]+back[i+1])
 const max=a.slice(1,155).reduce((x,y)=>x+y)
 console.log([label,max,28.96-require('./control47.json').main[5][2]-max].join())
}
console.log('constraints,max_reach_if_stopped,shortfall_if_stopped')
for(const i of [0,5]){
 const arg=samples[i],q=playback(...arg),k=arg[2][0][0],row=table(process.argv[2])[i]
 const path=holds.map((h,t)=>sub(q.at(k+t).p.Rw,[0,0,h]))
 apply(path,holds.map(()=>row[35]),holds.map(()=>row[45]),sub(path[0],q.at(k-1).p.Rw))
}
report('common')
const q=stream(1,0),p=holds.map(h=>sub(q.next().p.Rw,[0,0,h]))
for(const r of table(process.argv[3]))apply(p,holds.map((_,t)=>t===r[1]?r[4]:0),holds.map((_,t)=>t===r[1]?r[5]:0))
report('including_command_sample')
