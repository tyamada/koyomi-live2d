// Compare common-space wrist coordinates at every full explanation sample.
const assert=require('node:assert/strict')
const models=[require(process.argv[2]),require(process.argv[3]),require('./runtime49.cjs')]
const inputs=['34','36','38'].flatMap(n=>require('./cases'+n+'.cjs'))
const byAge=new Map()
for(const args of inputs){
 const streams=models.map(m=>m.playback(...args))
 let since=0
 const events=new Map(args[2])
 for(let k=0;k<=streams[2].end;k++){
  const t=k-streams[2].start
  const age=t-since
  if(events.has(t))since=t
  const pose=streams[2].at(k)
  if(pose.explain<1-1e-12)continue
  const [old,prev,next]=streams.map(s=>s.at(k).p.Rw)
  if(!byAge.has(age))byAge.set(age,[0,0,0,0,0,0])
  const r=byAge.get(age),a=Math.abs(old[2]-prev[2]),b=Math.abs(old[2]-next[2])
  assert(b<=a+1e-8,[age,a,b].join())
  r[0]++;r[1]+=a;r[2]+=b;r[3]=Math.max(r[3],a);r[4]=Math.max(r[4],b)
  r[5]+=Number(b<1e-8)
 }
}
console.log('age,ticks,sum_error48,sum_error49,max_error48,max_error49,aligned49')
for(const [age,r] of [...byAge].sort((x,y)=>x[0]-y[0]))console.log([age,...r].join())
