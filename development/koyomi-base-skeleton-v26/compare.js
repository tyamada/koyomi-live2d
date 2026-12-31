// Replay the same input protocol with a freshly measured model in each controller.
const fs=require('fs'), model=require('./skeleton.json'), poses=require('./poses.json')
const ref=require(process.argv[2]||'../koyomi-base-skeleton-v25/live.js')(model),s=require('./live.js')(model)
const rows=['action,tick,v25_max,v26_max,v25_mean,v26_mean,v25_lowest,v26_lowest,v26_margin,v26_seated,v26_com_x,v26_com_y,v26_com_z,v26_left_heel_x,v26_left_heel_z,v26_wrist_span,v25_margin,v25_wristL,v26_wristL,v25_peak_axis,v26_peak_axis']
let seed=743,rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
function run(label,n,mode){
 ref.target.set(s.target)
 for(let i=1;i<=n;i++){
 const elapsed=j=>j
 let a
 for(let n=elapsed(i-1);n<elapsed(i);n++)a=ref.tick()
 let b=s.tick(),g=b.ground,u=a.ground
 const errors=q=>q.map((v,i)=>Math.abs(v-s.target[i])),x=errors(a.q),y=errors(b.q)
 const avg=q=>q.reduce((a,b)=>a+b,0)/q.length
 let values=[Math.max(...x),Math.max(...y),avg(x),avg(y),Math.min(...u.pads.map(p=>p[1])),Math.min(...g.pads.map(p=>p[1])),g.margin,+g.seat,...g.com,b.p['Heel.L'][0],b.p['Heel.L'][2],b.p['Wrist.R'][0]-b.p['Wrist.L'][0],u.margin,a.q[s.offsets['Wrist.L']],b.q[s.offsets['Wrist.L']],x.indexOf(Math.max(...x)),y.indexOf(Math.max(...y))]
 rows.push([label,i,...values.map(v=>isFinite(v)?v.toFixed(5):'')].join(','))
 }}
for(let [k,pose] of Object.entries(poses)){
 for(let [j,v]of Object.entries(pose))s.set(j,v)
 run(k,k==='着座'?230:115,k);s.target.fill(0);run(k+'復帰',k==='着座'?230:Object.keys(model.steps).slice(0,2).includes(k)||k==='両腕交差'?145:140,k)
}
for(let j=0;j<8;j++){
 s.axes.forEach((a,i)=>s.target[i]=a.min+(a.max-a.min)*(j%2?Math.round(rand()):rand()))
 run('急変'+(j+1),40,'')
}
s.target.fill(0);run('復帰',200,'')
fs.writeFileSync('comparison.csv',rows.join('\n')+'\n')
