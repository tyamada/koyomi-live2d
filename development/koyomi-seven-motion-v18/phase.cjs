const fs=require('fs'),assert=require('assert/strict')
Object.assign(global,require('./timing.js'),{anchors:require('./anchors.js'),art:require('./landmarks.js')},require('./move.js'))
const {space,gap,norm3,blend3}=require('./solid.js')
const add3=(a,x,y,z)=>[a[0]+x,a[1]+y,a[2]+z]
const cache=scenes.map((s,i)=>Array.from({length:s[3]*4+1},(_,k)=>space(i,k/4)))
const idle=cache[0][0].p

const clamp=(x,n)=>Math.min(n,Math.max(0,x))
function combine(i,k,clock,fix,sync,weights,mask=120|(1<<i)){
 const get=j=>Number.isInteger(clock[j])?cache[j][clock[j]].p:space(j,clock[j]/4).p
 const value=j=>j<7 && mask&(1<<j)?control(j,clock[j]/4)*weights[j]:0
 const q=Array.from({length:7},(_,j)=>mask&(1<<j)?get(j):idle)
 const u=value(i)
 let p={}
 for(const key in idle){
  p[key]=idle[key].map((v,d)=>{
   let n=v
   for(let j=0;j<7;j++)if(mask&(1<<j))n+=weights[j]*(q[j][key][d]-v)
   return n
  })
 }
 // Symmetric offsets cancel in the original mass model.
 if((sync||!fix) && i===2 && (mask&8)){
  const bump=(centre,width)=>{
   const d=(clock[2]-centre)/width
   return Math.abs(d)<1?(1-d*d)**3:0
  }
  for(const [side,sign] of [['R',-1],['L',1]]){
   p[side+'k'][0]+=sign*2.4*bump(378,84)
   p[side+'w'][0]+=sign*7*bump(458,78)
   p[side+"w"][2]+=1.8*bump(226,72)
   p[side+"s"][0]+=sign*(1.5*bump(208,85)+1.2*bump(380,85))
   p[side+"e"][0]+=sign*(1.8*bump(208,85)+1.4*bump(380,85))
   for(const key in p)if(!/[ka]$/.test(key))p[key][2]-=.0115*1.8*bump(226,72)/.75
   p[side+'e'][0]+=sign*3*bump(458,78)
  }
 }
 if(!sync&&fix){
  function depth(key,z,mass){
   p[key][2]+=z
   for(const n in p)if(!/[ka]$/.test(n))p[n][2]-=mass*z/.75
  }
  if(i===0)depth('head',9*u*value(4)**2,.13)
  if(i===2){
   const lead=4*u*(1-u)
   p.head[1]-=3*lead+u;depth('head',6*lead+3*u,.13)
   for(const key in p)if(!/[ka]$/.test(key))p[key][2]+=-.58*u-.54*lead
   for(const [side,sign] of [['R',-1],['L',1]]){
    depth(side+'w',9*(u+lead),.0115)
    p[side+'w'][0]+=sign*14*lead
    p[side+'e'][0]+=sign*6*lead
    p[side+"k"][0]+=sign*(2.4*lead+2*u)
    p[side+"s"][0]+=sign*(2*lead+3.4*u)
   }
  }
 }
 const hip=blend3(p.Rh,p.Lh),s=blend3(p.Rs,p.Ls)
 const shapes=[],seams=new Set()
 function part(id,a,b,r,links=''){
  shapes.push({id,a,b,r})
  for(let k of links.split(' ').filter(Boolean))seams.add([k,id].sort().join(':'))
 }
 part('skull',add3(p.head,0,-6,0),add3(p.head,0,6,0),35)
 // Front facial envelope rotates with yaw and bends down when bowing.
 const yaw=value(4)*Math.PI/4,pitch=i===2?u*.67:0
 function facial(y,z){
  const forward=z*Math.cos(pitch)-y*Math.sin(pitch)
  return add3(p.head,forward*Math.sin(yaw),y*Math.cos(pitch)+z*Math.sin(pitch),forward*Math.cos(yaw))
 }
 part('nose',facial(5,30),facial(8,36),3,'skull')
 part('jaw',facial(20,25),facial(24+(value(5)*4),22),10,'skull')
 part('neck',p.head,s,11,'skull')
 part('chest',blend3(s,hip,.145),blend3(s,hip,.41),29+(value(6)),'neck')
 part('shoulders',p.Rs,p.Ls,13,'chest neck')
 part('waist',blend3(s,hip,.41),hip,25,'chest')
 part('pelvis',blend3(p.Rh,p.Lh,.28),blend3(p.Rh,p.Lh,.72),24,'waist')
 for(let n of ['R','L']){
  let sign=n==='R'?-1:1
  let a=p[n+'a'],k=p[n+'k'],h=blend3(p[n+'h'],hip,.47),shoulder=p[n+'s'],e=p[n+'e'],w=p[n+'w']
  h[0]+=sign*1.65
  const aboveKnee=blend3(h,k,.69)
  part(n+'thigh',h,aboveKnee,20,'pelvis waist')
  part(n+'knee',aboveKnee,k,15,n+'thigh')
  part(n+'shin',k,a,13,n+'knee')
  part(n+'heel',a,[a[0],518,0],13,n+'shin')
  part(n+'sole',[a[0],518,-3],[a[0]+sign*5,518,38],14,n+'heel')
  part(n+'upper',shoulder,e,13,'chest shoulders')
  part(n+'sleeve',shoulder,blend3(shoulder,e,.45),16,'shoulders chest '+n+'upper')
  part(n+'fore',e,w,10,n+'upper')
  let angle=-sign*.105*(1-(i===2?u:0))+(sign<0&&i<2?u*(i===0?Math.PI-.15:Math.PI*.52):0)
  function hand(x,y,z=0){return add3(w,x*Math.cos(angle)-y*Math.sin(angle),x*Math.sin(angle)+y*Math.cos(angle),z)}
  part(n+'palm',w,hand(0,22),9,n+'fore')
  for(let d=0;d<4;d++){
   let x=(d-1.5)*5.05
   part(n+'digit'+d,hand(x,26),hand(x*1.08-sign*.65,[46,53,51,44][d]),2.32,n+'palm')
  }
  part(n+'thumb',hand(-sign*7,13),hand(-sign*13,24),2.8,n+'palm')
 }
 return {shapes,seams,p}
}
const seams=cache[0][0].seams,parts=cache[0][0].shapes.map(x=>x.id)
const pairs=parts.flatMap((a,i)=>parts.slice(0,i).flatMap((b,j)=>seams.has([a,b].sort().join(':'))?[]:[[i,j]]))

function schedule(a,b,cut,delay,stop=null,fix=true){
 const n=4*scenes[a][3],peak=4*scenes[a][4],hold=4*scenes[a][5]
 let resume=n,phase=t=>t
 if(b!==null){
  if(!fix)resume=cut
  else if(cut<peak-24){
   // Turn the playhead around over 867 ms with zero acceleration at both ends.
   resume=cut*2+104
   phase=t=>{
    if(t<=cut)return t
    if(t>=cut+104)return resume-t
    const r=(t-cut)/104
    return cut+104*(r-2*r**3+r**4)
   }
  }else if(cut<=hold){
   const start=Math.max(cut,peak)
   resume=start+n-hold
   phase=t=>t<start?t:hold+t-start
  }else{
   // Ease into a faster release on the returning limb.
   const len=Math.ceil((n-cut)*.97)
   resume=cut+len
   phase=t=>t<=cut?t:t+(n-resume)*((t-cut)/len)**3
  }
 }
 const start=Math.max(0,-delay),change=start+resume
 const end=4*Math.ceil(Math.max(start+delay+600,start+720,change+(b===null?0:4*scenes[b][3]))/4)
 return {end,change,at(t){
  const next=b!==null&&t>=change,i=next?b:a
  const clock=[0,0,0,t-start-delay,t-start-31,t-start-57,t-start-13].map((x,j)=>clamp(x,scenes[j][3]*4))
  clock[i]=clamp(next?t-change:phase(t-start),scenes[i][3]*4)
  const weights=Array(7).fill(1)
  if(stop!==null && t>=start+cut){
   const r=fix?clamp((t-start-cut)/(stop===3?192:88),1):1
   weights[stop]=1-r**3*(10+r*(-15+6*r))
  }
  return combine(i,t,clock,fix,false,weights)
 }}
}
const cases=[]
for(const d of [-240,-120,-60,60,120,240])for(let a=0;a<3;a++)cases.push([a,null,null,d,null])
for(let a=0;a<3;a++)for(let b=0;b<3;b++)if(a!==b)for(const [f,d] of [[.24,60],[.5,-120],[.78,120]])cases.push([a,b,Math.round(f*scenes[a][3]*4),d,null])
for(let j=3;j<7;j++)for(const [k,d] of [[170,-60],[280,60],[390,0]])cases.push([2,null,k,d,j])
function synchronous(mask,k){
 const i=[0,1,2].find(j=>mask&(1<<j))??7
 return combine(i,k,scenes.map(s=>clamp(k,s[3]*4)),true,true,Array(7).fill(1),mask)
}
module.exports={synchronous,schedule,cases}
if(require.main===module){
assert(['before','after'].includes(process.argv[2]))
const rows=['id,first,next,cut,balance_delay,stop,handoff,end,min_gap,pair,tick,bad_ticks,min_left,max_left,margin,min_vertical,max_friction,max_wrist_step,max_load_step']
fs.mkdirSync("cases18",{recursive:true})
const fix=process.argv[2]==='after'
for(const [id,args] of cases.entries()){
 const plan=schedule(...args,fix)
 let wrist=null,step=0,loadstep=0
 let min=Infinity,pair,tick,bad=0,L=1,H=0,M=100,Y=1,F=0
 const X=[],Z=[],samples=[],loads=[]
 for(let k=0;k<=plan.end;k++){
  const {p,shapes}=plan.at(k)
  if(wrist)step=Math.max(step,norm3(wrist,p.Rw));wrist=p.Rw
  let low=Infinity
  for(const [i,j] of pairs){
   const d=gap(shapes[i],shapes[j])
   if(d<min){min=d;pair=parts[i]+'-'+parts[j];tick=k}
   low=Math.min(low,d)
  }
  bad+=+(low<=0)
  X.push({...p,Rfoot:[139-180.22,169-180.22,532],Lfoot:[192-180.22,221-180.22,532]})
  Z.push({...Object.fromEntries(Object.entries(p).map(([id,[x,y,z]])=>[id,[z,y]])),Rfoot:[-3,38,532],Lfoot:[-3,38,532]})
  if(fix)samples.push(shapes.flatMap(q=>[...q.a,...q.b,q.r]))
 }
 for(let k=0;k<=plan.end;k++){
  const [x,z]=[X,Z].map(arr=>force(t=>arr[Math.min(plan.end,Math.max(0,Math.round(t*120)))],k/120))
  L=Math.min(L,x.left);H=Math.max(H,x.left);M=Math.min(M,z.cop+3,38-z.cop);Y=Math.min(Y,z.vertical);F=Math.max(F,Math.hypot(x.friction,z.friction))
  if(k)loadstep=Math.max(loadstep,Math.abs(loads[k-1][0]-x.left))
  loads.push([x.left,x.com,z.com,x.cop,z.cop])
 }
 if(samples.length)fs.writeFileSync('cases18/'+id+'.json',JSON.stringify({samples,loads}))
 rows.push([id,...args,plan.change,plan.end,min,pair,tick,bad,L,H,M,Y,F,step,loadstep].join())
}
fs.writeFileSync(process.argv[2]+'.csv',rows.join('\n')+'\n')
}
