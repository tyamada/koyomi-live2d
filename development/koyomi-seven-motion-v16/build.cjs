const fs=require('fs'),assert=require('assert/strict')
Object.assign(global,{art:require('./landmarks.js'),anchors:require('./anchors.js')},require('./timing.js'))
const {scenes,names,sample,control}=require('./move.js')
let prev=process.argv[2]||'../koyomi-seven-motion-v2',ref=process.argv[3]||'../koyomi-seven-motion-v4'
const save=(path,obj)=>fs.writeFileSync(path,JSON.stringify(obj,(k,v)=>typeof v==='number'?+v.toFixed(7):v)+'\n')
const table=['motion,version,angle,hz,min_left_pct,max_left_pct,min_vertical_bw,max_vertical_bw,min_side_margin_px,max_com_excursion_px,max_load_step_pp,max_friction,ankle_drift_px,width_change_px'],rows=['motion,frame,com_x,cop_x,left_pct,right_pct,vertical_bw']
for(let [i,[title,id,param,N]] of scenes.entries()){
 const tracks=[],Segments=[0,0],old=JSON.parse(fs.readFileSync((i===3?ref:prev+'/motions')+'/'+id+'.json'))
 for(let f=1;f<=N;f++)Segments.push(0,f/30,control(i,f)*(i===4?45:1))
 for(let j=0;j<8;j++){
  let tr=Array.from({length:N+1},(_,k)=>sample(i,j,k))
  tracks.push(tr);assert.deepEqual(tr[0],tr[N])
  const anchor=anchors['neutral'+j]
  assert.deepEqual(tr[0],anchor)
  function baseline(k){
   const q=old.tracks[j][Math.round(k)]
   if(i===3)return q
   let p={Rfoot:anchor.Rfoot,Lfoot:anchor.Lfoot}
   for(let [n,key] of Object.entries(names))p[key]=q.p[n]
   return p
  }
  function test(ver,hz,get,u=1,g=1){
   let at=t=>get(Math.min(N,Math.max(0,t*30))),start=at(0),l=[],y=[],m=[],step=[],delta=[],fr=[],drift=0,width=0
   for(let k=0;k<=N*hz/30;k++){
    let t=k/hz,p=at(t)
    for(let n of ['Ra','La','Rfoot','Lfoot']){
     if(ver!=='v2')assert.deepEqual(p[n],anchor[n])
     drift=Math.max(drift,...p[n].map((x,d)=>Math.abs(x-start[n][d])))
    }
    width=Math.max(width,Math.abs((p.La[0]-p.Ra[0])-(start.La[0]-start.Ra[0])))
    if(j%2)continue
    let q=force(at,t,1/hz,u,g)
    assert(q.vertical>0)
    if(j%4===0){
     if(l.length)step.push(Math.abs(l.at(-1)-q.left*100))
     l.push(q.left*100)
     if(!j&&ver==='v6'&&hz===30)rows.push([id,k,q.com,q.cop,100*q.left,100*q.right,q.vertical].join())
    }else{
     const [,,,a,b]=p.Rfoot
     m.push(Math.min(q.cop-Math.min(a,b),Math.max(a,b)-q.cop))
    }
    fr.push(q.friction);y.push(q.vertical);delta.push(Math.abs(q.com-cx(start)))
   }
   let values=[Math.min(...l),Math.max(...l),Math.min(...y),Math.max(...y),Math.min(...m),Math.max(...delta),Math.max(...step),Math.max(...fr),drift,width]
   table.push([id,ver,j*45,hz,...values.map(n=>Number.isFinite(n)?n.toFixed(5):'')].join())
  }
  test(i===3?'v4':'v2',30,baseline)
  test('v6',30,f=>tr[Math.round(f)])
  test('v6',120,f=>sample(i,j,f))
  if(!(j%2))for(let u of [.8,1.2])for(let g of [.85,1.15])test('mass'+u+'g'+g,120,f=>sample(i,j,f),u,g)
 }
 save('motions/'+id+'.json',{name:title,fps:30,tracks})
 save('motions/'+id+'.motion3.json',{Version:3,Meta:{Duration:N/30,Fps:30,Loop:false,AreBeziersRestricted:true,CurveCount:1,TotalSegmentCount:N,TotalPointCount:N+1,UserDataCount:0,TotalUserDataSize:0},Curves:[{Target:'Parameter',Id:param,Segments}]})
 if(i===3)assert.deepEqual(JSON.parse(fs.readFileSync('motions/balance.json')).tracks,old.tracks)
}
fs.writeFileSync('checks.csv',table.join('\n')+'\n')
fs.writeFileSync('load.csv',rows.join('\n')+'\n')
