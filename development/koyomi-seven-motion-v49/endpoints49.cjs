const {single,playback}=require('./runtime49.cjs')
const assert=require('node:assert/strict')
const distance=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]))
const gap=(a,b)=>Math.max(...a.shapes.flatMap((s,j)=>[distance(s.a,b.shapes[j].a),distance(s.b,b.shapes[j].b),Math.abs(s.r-b.shapes[j].r)]))
console.log('action,seconds,view,start_gap,end_gap')
for(let i=0;i<7;i++)for(const v of [null,0,45,90,135,180,225,270,315]){
 const idle=single(0,0,v),t=4*scenes[i][3]
 const a=gap(single(i,0,v),idle),b=gap(single(i,t,v),idle)
 console.log([scenes[i][1],t/120,v??'base',a,b].join())
 assert(a<1e-9&&b<1e-9)
}
const a=playback(0,0,[[200,1]]),b=playback(2,0,[[200,1]]),free=playback(0,0,[])
const lines=['tick,seconds,wrist_gap,change_vs_uninterrupted']
for(let k=0;k<=240;k++){
 const [p,q,r]=[a,b,free].map(x=>x.at(200+k).p.Rw)
 lines.push([k,k/120,distance(p,q),distance(p,r)].join())
 if(k>=154)assert.equal(distance(p,q),0)
}
require('fs').writeFileSync('handover49.csv',lines.join('\n')+'\n')
