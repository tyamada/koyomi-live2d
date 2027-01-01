// Compare numerical outputs only. Runtime does not depend on previous versions.
const assert=require('node:assert/strict')
const runs=[require(process.argv[2]),require(process.argv[3]),require('./runtime49.cjs')]
console.log('view,tick,y43,y48,y49,depth_delta43_49,delta_y43_49')
for(const view of [null,0,45,90,135,180,225,270,315]){
 const streams=runs.map(m=>m.stream(1,0,view))
 for(let i=0;i<=456;i++){
  const poses=streams.map(q=>q.next())
  if(i===200){
   const [a,b,c]=poses.map(x=>x.p.Rw)
   assert(Math.hypot(...c.map((x,j)=>x-a[j]))<1e-8)
   console.log([view??'base',i,a[1],b[1],c[1],c[2]-a[2],c[1]-a[1]].join())
  }
 }
}
// Include every full-weight frame across all combined inputs.
const fs=require('node:fs'),models=[require(process.argv[2]),require('./runtime49.cjs')]
const lines=['case,full_ticks,apex_count,max_abs_y_delta,max_apex_error_xyz,max_abs_depth_delta']
for(const [id,args] of [...require('./cases34.cjs'),...require('./cases36.cjs'),...require('./cases38.cjs')].entries()){
 const [left,right]=models.map(m=>m.playback(...args))
 let n=0,dy=0,err=0,dz=0,peaks=0
 let start=0,arm=args[0]
 const inputs=new Map(args[2])
 for(let k=0;k<=right.end;k++){
  const t=k-right.start
  if(inputs.has(t)){start=t;arm=inputs.get(t)}
  const a=left.at(k),c=right.at(k)
  if(c.explain<1-1e-12)continue
  n++
  dy=Math.max(dy,Math.abs(a.p.Rw[1]-c.p.Rw[1]))
  dz=Math.max(dz,Math.abs(a.p.Rw[2]-c.p.Rw[2]))
  if(arm===1&&t-start===200){
   peaks++
   err=Math.max(err,Math.hypot(...a.p.Rw.map((x,i)=>x-c.p.Rw[i])))
  }
 }
 lines.push([id,n,peaks,dy,err,dz].join())
 assert(err<1e-8&&dy<1e-8)
}
fs.writeFileSync('height49.csv',lines.join('\n')+'\n')
