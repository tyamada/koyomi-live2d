const {playback,normalize}=require('./runtime35.cjs')
// Preserve the full validity interval of existing calibrated prefixes,
// including the common tail after the arm transition has finished.
const ranges={...require('./ranges35.json')}
for(const [m,d,arms,g=[]] of require('./cases34.cjs')){
 const e=normalize(arms),times=[...new Set([...e,...g].map(x=>x[0]))].sort((a,b)=>a-b)
 for(let i=0;i<=times.length;i++){
  const until=times[i]??Infinity
  const k=JSON.stringify([m,d,e.filter(x=>x[0]<until),g.filter(x=>x[0]<until)])
  ranges[k]=Math.max(ranges[k]??0,until+Math.max(-d,0))
 }
}
const fs=require('fs')
function predict(m,d,arms,g=[]){
 const e=normalize(arms),inputs=[...new Set([...e,...g].map(x=>x[0]))].sort((a,b)=>a-b)
 return [-Math.max(0,-d),...inputs].map((u,i)=>{
  const a=i?e.filter(x=>x[0]<=u):[],c=i?g.filter(x=>x[0]<=u):[]
  const through=ranges[JSON.stringify([m,d,a,c])]
  if(through===Infinity)return null
  if(through!==undefined&&i<inputs.length&&inputs[i]+Math.max(-d,0)<=through)return null
  const q=playback(m,d,a,c),cut=through??(i?u+q.start:0)
  if(cut>=q.end)return null
  return [cut,a.length?q.start+a.at(-1)[0]:null,Array.from({length:q.end+1},(_,t)=>q.at(t).p)]
 }).filter(Boolean)
}
module.exports=predict
if(require.main===module)for(const [i,args] of require('./cases36.cjs').entries()){
 if(i%4!==+process.argv[2]||i<+process.argv[3]||i>=+process.argv[4])continue
 const [m,d,e,g]=args
 fs.writeFileSync('forecast/'+i+'.json',JSON.stringify(predict(...args)))
 fs.writeFileSync('forecast/r'+i+'.json',JSON.stringify(predict((m+1)%3,d,[normalize(e).at(-1)],g)))
}
