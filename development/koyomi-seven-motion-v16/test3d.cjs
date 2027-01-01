const fs=require('fs'),assert=require('assert/strict')
Object.assign(global,require('./timing.js'),{anchors:require('./anchors.js'),art:require('./landmarks.js')},require('./move.js'))
const {space,gap,norm3,blend3}=require('./solid.js')
const mid=(a,b)=>({a:blend3(a.a,b.a),b:blend3(a.b,b.b),r:(a.r+b.r)/2})
const speed=(a,b)=>Math.max(norm3(a.a,b.a),norm3(a.b,b.b))+Math.abs(a.r-b.r)
// A segment's Hausdorff displacement cannot exceed that of its fastest endpoint.
function bound(a,b,c,d,x,y,depth=0){
 const D=speed(a,c)+speed(b,d),lo=Math.min(x,y)-D/2
 if(lo>.30)return lo
 if(depth>=15||x<=0||y<=0)return lo
 const m=mid(a,c),n=mid(b,d),v=gap(m,n)
 return Math.min(bound(a,b,m,n,x,v,depth+1),bound(m,n,c,d,v,y,depth+1))
}
const data={}
let log=['motion,variant,part1,part2,overlap_samples,min_gap_px,frame_at_min'],series=['motion,frame,overlaps_before,overlaps_after,min_gap_px,com_z,cop_z,fore_aft_margin,left_fraction'],report=[]
const fixed=space(0,0).shapes.filter(a=>/heel|sole/.test(a.id))
for(let [i,[title,id,,N]] of scenes.entries()){
 let originalZ=[],maxChange=0;let summary={id,samples:N*4+1}
 for(let fix of [false,true]){
 let key=fix?'after':'before',qs=[],counts=[],solids=[]
 for(let k=0;k<=4*N;k++)solids.push(space(i,k/4,fix))
 const {shapes,seams}=solids[0]
 const pairs=[],excluded=[]
 shapes.forEach((a,h)=>shapes.slice(0,h).forEach((b,l)=>{
  let s=[a.id,b.id].sort().join(':')
  ;(seams.has(s)?excluded:pairs).push({h,l,s,min:Infinity,num:0})
 }))
 if(fix)data[id]={hz:120,parts:shapes.map(q=>q.id),seams:Array.from(seams),samples:solids.map(({shapes})=>shapes.flatMap(q=>[...q.a,...q.b,q.r].map(x=>+x.toFixed(6))))}
 let bad=0,worst=Infinity,lower=Infinity,margin=Infinity,maxZ=-Infinity,minZ=Infinity
 const Z=solids.map(({p})=>{
  const q=Object.fromEntries(Object.entries(p).map(([k,[x,y,z]])=>[k,[z,y]]))
  q.Lfoot=q.Rfoot=[-3,38,532];return q
 })
 for(let [k,{shapes:S,p}] of solids.entries()){
  const prev=k?solids[k-1].shapes:null
  let n=0,min=Infinity
  for(let z of pairs){
   let {h,l}=z,a=S[h],b=S[l],d=gap(a,b)
   if(d<z.min){z.min=d;z.f=k/4}
   if(d<0){z.num++;n++}
   min=Math.min(min,d)
   if(fix&&prev)lower=Math.min(lower,bound(prev[h],prev[l],a,b,z.last,d))
   z.last=d
  }
  if(n)bad++
  worst=Math.min(worst,min)
  const at=t=>Z[Math.max(0,Math.min(N*4,Math.round(t*120)))]
  const q=force(at,k/120)
  if(!fix)originalZ.push(q.com);else maxChange=Math.max(maxChange,Math.abs(q.com-originalZ[k]))
  let m=Math.min(q.cop+3,38-q.cop)
  margin=Math.min(m,margin);minZ=Math.min(minZ,q.com);maxZ=Math.max(maxZ,q.com)
  if(fix){
   assert.deepEqual(S.filter(a=>/heel|sole/.test(a.id)),fixed)
   assert(S.every(a=>Math.max(a.a[1],a.b[1])+a.r<=532))
   const F=sample(i,0,k/4)
   for(let [name,[x,y,z]] of Object.entries(p))assert(x===F[name][0]-180.22&&y===F[name][1]&&Number.isFinite(z))
   const connected=new Set([0])
   for(let r=0;r<5;r++)for(let {h,l} of excluded)if(gap(S[h],S[l])<=0&&(connected.has(h)||connected.has(l))){connected.add(l);connected.add(h)}
   assert.equal(connected.size,S.length)
   let left=force(t=>sample(i,0,t*30),k/120).left
   series.push([id,k/4,summary.counts[k],n,min,q.com,q.cop,m,left].join())
  }
  counts.push(n)
 }
 for(let z of pairs)log.push([id,key,...z.s.split(':'),z.num,z.min,z.f].join())
 summary[key]={bad,worst,margin,minZ,maxZ}
 if(!fix)summary.counts=counts
 else{
  delete summary.counts
  Object.assign(summary,{shapes:shapes.length,pairs:pairs.length,seams:excluded.length,continuousLowerBound:lower})
  summary.maxDepthComChange=maxChange;assert(maxChange<1e-8&&margin>=summary.before.margin-1e-8)
  assert(bad===0&&lower>.29&&margin>0);console.log(id,summary.before.bad,bad,worst.toFixed(3),lower.toFixed(4),margin.toFixed(2))
 }
 }
 report.push(summary)
}
fs.writeFileSync('clearance.csv',log.join('\n')+'\n')
fs.writeFileSync('contact.csv',series.join('\n')+'\n')
fs.writeFileSync('report.json',JSON.stringify(report,null,2)+'\n')
fs.writeFileSync('volumes.json',JSON.stringify(data)+'\n')
