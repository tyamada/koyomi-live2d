const {tests,selected,sequence}=require('./release.cjs'),fs=require('fs'),assert=require('assert/strict')
let rows=['case,tick,remaining_ticks,depth_offset,max_pose_diff']
for(const [i,[a,d,e]] of tests.entries())if(e.length){
 const q=selected(i),l=e.at(-1),t=q.start+l[0]+208,r=sequence((a+1)%3,d,[l])
 let max=0
 for(let k=t;k<=q.end;k++){
  let p=q.at(k),b=r.at(k)
  for(let key in p.p)max=Math.max(max,Math.hypot(...p.p[key].map((v,j)=>v-b.p[key][j])))
  assert.equal(p.hand,b.hand);assert.equal(q.offset[k],0)
 }
 assert.equal(max,0);rows.push([i,t,q.end-t,q.offset[t],max].join())
}
fs.writeFileSync('end21.csv',rows.join('\n')+'\n')
