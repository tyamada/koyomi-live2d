const fs=require('fs'),assert=require('node:assert/strict'),m=require('./skeleton.json'),make=require('./live.js')
const inverse=require('./forces.js')(m)
let result=[]
for(let [dir,cut] of [[1,73],[1,124],[-1,181],[-1,72]]){
 const s=make(m),key=()=>{for(let [k,v] of Object.entries(m.steps['着座']))s.set(k,v)}
 let frames=[]
 function record(a){
 assert(!s.warning)
 for(let side of ['.R','.L']){
 const h=a.p['Heel'+side]
 assert(Math.abs(Math.abs(h[0])-75)<1e-8&&Math.abs(h[1])<1e-8&&Math.abs(h[2]+65)<1e-8)
 }
 frames.push({p:a.p,g:a.ground,t:a.progress})
 }
 key()
 if(dir<0){for(let j=0;j<s.sitTicks;j++)s.tick();s.target.fill(0)}
 record(s.current)
 for(let i=0;i<cut;i++)record(s.tick())
 if(dir>0)s.target.fill(0);else key()
 for(let i=0;i<s.sitTicks+2*s.brakeTicks;i++)record(s.tick())
 assert.equal(s.current.progress,dir>0?0:1)
 let f=inverse(frames,60,1.75),min=Math.min(...f.map(x=>x.margin)),mu=Math.max(...f.map(x=>x.mu))
 assert(min>0&&mu<.2)
 result.push({dir,cut,min,mu})
}
console.log(result)
const a=fs.readFileSync('comparison.csv','utf8').trim().split('\n').slice(1).map(x=>x.split(','))
assert(a.length===2520)
for(let r of a)if(r[0].startsWith('急変'))assert(+r[8]>0)
assert(fs.readFileSync('audit.csv','utf8').trim().split('\n').length===5040)
// With both stability options off, compare the same 320 rapid commands.
const follow=make(m)
const ref=require(process.argv[2]||'../koyomi-base-skeleton-v29/live.js')(m)
ref.autoBalance=follow.autoBalance=false
let seed=743
function random(){return (seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296}
const abrupt=a.filter(r=>r[0].startsWith('急変'))
for(let j=0;j<8;j++){
 follow.axes.forEach((v,i)=>follow.target[i]=v.min+(v.max-v.min)*(j%2?Math.round(random()):random()))
 for(let i=0;i<40;i++){
 ref.target.set(follow.target);const q=follow.tick().q
 assert.deepEqual(q,ref.tick().q)
 }
}

const sixth=abrupt.filter(r=>r[0]==='急変6')
assert.equal(sixth.length,40)
assert(+sixth.at(-1)[3]<103.58291)
assert(Math.max(...sixth.map(r=>+r[3]))<=Math.max(...sixth.map(r=>+r[2])))

const fourth=abrupt.filter(r=>r[0]==='急変4')
assert.equal(fourth.length,40)
assert(+fourth.at(-1)[3]<97.34485)
assert(+sixth.at(-1)[3]<=+sixth.at(-1)[2])

// The passive pivot shares pitch with the waist and spine. Reconstruct
// both measured lengths and the total pitch on the dense sitting path.
const s=make(m)
let previous=0
for(let i=0;i<=8*s.sitTicks;i++){
 const q=s.stance('着座',i/(8*s.sitTicks)),{p,r,lumbar,transfer}=s.fk(q)
 assert(lumbar>=0&&lumbar<=21.65+1e-8)
 for(const [a,b] of [['Waist','Lumbar'],['Lumbar','LumbarUpper'],['LumbarUpper','Spine'],['Spine','Chest']]){
 const span=Math.hypot(...p[a].map((v,j)=>v-p[b][j]))
 assert(Math.abs(span-Math.hypot(...m.nodes[b].local))<1e-8)
 }
 const pitch=Math.atan2(r.Spine[7],r.Spine[4])*180/Math.PI
 assert(Math.abs(pitch-transfer-13.95*q[s.offsets.Waist]/14*(-q.rock/9)-q[s.offsets.Spine]-q[s.offsets.Waist])<1e-8)
 const chest=Math.atan2(r.Chest[7],r.Chest[4])*180/Math.PI
 assert(Math.abs(chest-13.95*q[s.offsets.Waist]/14*(-q.rock/9)-q[s.offsets.Chest]-q[s.offsets.Spine]-q[s.offsets.Waist])<1e-8)
 const spine=pitch-lumbar-Math.atan2(r.Waist[7],r.Waist[4])*180/Math.PI
 assert(spine>=-1e-8&&spine<=16+1e-8&&chest-pitch>=-1e-8&&chest-pitch<=12+1e-8)
 const elbow=q[s.offsets['Elbow.R']]
 assert(elbow>=previous-1e-8&&elbow<=58+1e-8)
 previous=elbow
}
const data=JSON.parse(fs.readFileSync('physical.json','utf8'))
assert(data.normal[0]>=21.89&&data.dense[0]>=21.88&&data.minMargin>=21.0)
assert(data.now.pad<1e-7)
assert(data.normal[3]<.0233&&data.dense[3]<.0233&&data.maxMu<=.0234)
assert(data.baseline[3]<.1081&&data.baseline[7]===0&&data.maxMu<=.0233)
assert(data.minMargin>=21.0543 && data.normal[0]>=22.1422 && data.dense[0]>=22.0759)
assert(data.baseline[3]<=.105 && data.baseline[0]>=3.0527)
assert(data.minMargin>=21.1702 && data.maxMu<=.0232 && data.baseline[0]>=3.1453)
assert(data.baseline[3]<=.1037 && data.baseline[0]>=4.2335 && data.minMargin>=21.1966)
