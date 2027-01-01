// Keep the measured horizontal and vertical trajectory. At each sample,
// bound allowable depth velocity and its first difference independently.
const {playback}=require('./runtime48.cjs')
const reference=require(process.argv[2])
const cases=require('./cases34.cjs')
const sub=(x,y)=>x.map((v,j)=>v-y[j])
const {steps,pulse}=require('./control48.json')
const hold=Array(303).fill(0)
steps.forEach((s,i)=>pulse[i].forEach((x,j)=>{if(s+j<302)hold[s+j+1]+=x}))
const rows=require('fs').readFileSync(process.argv[3],'utf8').trim().split('\n')
const keys=rows.shift().split(',')
console.log('case,tick,depth_without_curve,target_depth,current_depth,positive_step,negative_step,positive_delta,negative_delta')
for(const i of [0,5]){
 const args=cases[i],a=playback(...args),b=reference.playback(...args),start=args[2][0][0]
 const r=rows[i].split(',').map(Number)
 const cap=(j,d)=>Math.sqrt(Math.max(0,(r[keys.indexOf(j+'_47')]+1e-9)**2-d[0]**2-d[1]**2))
 let prev=a.at(start-1).p.Rw,last
 for(let k=0;k<=302;k++){
  const p=a.at(start+k).p.Rw,q=sub(p,[0,0,hold[k]])
  const v=sub(q,prev),acc=last?sub(v,last):[0,0,0]
  const s=cap('wrist_step',v),h=cap('wrist_delta',acc)
  console.log([i,k,q[2],b.at(start+k).p.Rw[2],p[2],s-v[2],s+v[2],h-acc[2],h+acc[2]].join())
  last=v;prev=q
 }
}
