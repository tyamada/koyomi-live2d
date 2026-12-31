// Sample post-contact leg motion independently of the display refresh rate.
const assert=require('node:assert/strict'),m=require('./skeleton.json'),s=require('./live.js')(m)
const rows=['tick,kneeR,kneeL,pelvisHeight,pelvisDepth,footDrift,pelvisTravel']
let start,maxTravel=0,fixed,low=Infinity,peak=0
for(let i=114*16;i<=228*16;i++){
 const q=s.stance('着座',i/(228*16)),f=s.fk(q),g=s.contact(f,'着座',true)
 assert(g.seat)
 const point=k=>f.p[k].map((x,j)=>x+g.off[j])
 const pads=['.R','.L'].flatMap(side=>['Heel','Ball'].map(k=>point(k+side))).flat()
 fixed??=pads
 const drift=Math.max(...pads.map((x,j)=>Math.abs(x-fixed[j])))
 assert(drift<1e-7)
 const [x,height,z]=point('Pelvis'),r=q[s.offsets['Knee.R']],l=q[s.offsets['Knee.L']]
 assert(Math.abs(r-l)<1e-9)
 low=Math.min(low,r);peak=Math.max(peak,height)
 start??=[x,height,z]
 const travel=Math.hypot(x-start[0],height-start[1],z-start[2])
 assert(travel<.835)
 maxTravel=Math.max(maxTravel,travel)
 rows.push([i/16,r,l,height,z,drift,travel].join(','))
}
console.log(low,peak,maxTravel)
require('fs').writeFileSync('landing.csv',rows.join('\n')+'\n')
// Check the complete descent including the waist/thigh approach, at 16x.
for(let i=0;i<=228*16;i++){
 const f=s.evaluate(s.stance('着座',i/(228*16)),0)
 assert.equal(f.blocked,0,'contact at tick '+i/16)
}
