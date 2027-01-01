const fs=require('fs'),assert=require('assert/strict')
Object.assign(global,require('./timing.js'),{anchors:require('./anchors.js'),art:require('./landmarks.js')},require('./move.js'))
const {space,gap,norm3,blend3}=require('./solid.js')
const add3=(a,x,y,z)=>[a[0]+x,a[1]+y,a[2]+z]
const cache=scenes.map((s,i)=>Array.from({length:s[3]*4+1},(_,k)=>space(i,k/4)))
const idle=cache[0][0].p

const clamp=(x,n)=>Math.min(n,Math.max(0,x))
function combine(i,k,clock,fix,sync,weights,mask=120|(1<<i),mix=null){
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
 let bend=i===2?u:0,roll=i<2?u*(i===0?Math.PI-.15:Math.PI*.52):0
 if(mix){p=mix.p;bend=mix.bend;roll=mix.hand}
 const hip=blend3(p.Rh,p.Lh),s=blend3(p.Rs,p.Ls)
 const shapes=[],seams=new Set()
 function part(id,a,b,r,links=''){
  shapes.push({id,a,b,r})
  for(let k of links.split(' ').filter(Boolean))seams.add([k,id].sort().join(':'))
 }
 part('skull',add3(p.head,0,-6,0),add3(p.head,0,6,0),35)
 // Front facial envelope rotates with yaw and bends down when bowing.
 const yaw=value(4)*Math.PI/4,pitch=bend*.67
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
  let angle=-sign*.105*(1-bend)+(sign<0?roll:0)
  function hand(x,y,z=0){return add3(w,x*Math.cos(angle)-y*Math.sin(angle),x*Math.sin(angle)+y*Math.cos(angle),z)}
  part(n+'palm',w,hand(0,22),9,n+'fore')
  for(let d=0;d<4;d++){
   let x=(d-1.5)*5.05
   part(n+'digit'+d,hand(x,26),hand(x*1.08-sign*.65,[46,53,51,44][d]),2.32,n+'palm')
  }
  part(n+'thumb',hand(-sign*7,13),hand(-sign*13,24),2.8,n+'palm')
 }
 return {shapes,seams,p,bend,hand:roll}
}
const seams=cache[0][0].seams,parts=cache[0][0].shapes.map(x=>x.id)
const pairs=parts.flatMap((a,i)=>parts.slice(0,i).flatMap((b,j)=>seams.has([a,b].sort().join(':'))?[]:[[i,j]]))

function schedule(a,b,cut,delay,stop=null,fix=true){
 if(b!==null)return sequence(a,delay,[[cut,b]])
 const resume=4*scenes[a][3]
 const start=Math.max(0,-delay),change=start+resume
 const end=4*Math.ceil(Math.max(start+delay+600,start+720,change)/4)
 return {end,change,at(t){
  const i=a
  const clock=[0,0,0,t-start-delay,t-start-31,t-start-57,t-start-13].map((x,j)=>clamp(x,scenes[j][3]*4))
  clock[i]=clamp(t-start,scenes[i][3]*4)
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

const ease=x=>x**3*(10+x*(-15+6*x))
function polar(p){
 const [x,y]=p.Rw.map((v,k)=>v-p.Re[k])
 let a=Math.atan2(-x,y)
 if(a<-1.3)a+=2*Math.PI
 return [a,Math.hypot(x,y)]
}
function crossfade(a,b,w,u){
 const p={}
 for(const key in a.p)p[key]=blend3(a.p[key],b.p[key],w)
 const arm=u+.19*Math.sin(2*Math.PI*u)/(2*Math.PI)
 const [aa,ra]=polar(a.p),[ab,rb]=polar(b.p),theta=aa+(ab-aa)*arm,r=ra+(rb-ra)*u
 const wristX=p.Rw[0]
 p.Rw[0]=p.Re[0]-r*Math.sin(theta)
 p.Rw[1]=p.Re[1]+r*Math.cos(theta)
 for(const key in p)if(!/[ka]$/.test(key))p[key][0]+=(wristX-p.Rw[0])*.0115/.75
 const slack=4*w*(1-w)*(b.bend-a.bend)**2
 p.head[1]-=4*slack; p.head[2]+=6*slack; for(const key in p)if(!/[ka]$/.test(key))p[key][2]-=slack*6*.13/.75
 for(const [side,dir] of [['R',-1],['L',1]]){
  p[side+'s'][0]+=dir*2*slack
  p[side+'e'][0]+=dir*3*slack
  p[side+'w'][2]+=10*slack
 }
 return {p,hand:a.hand+(b.hand-a.hand)*u,bend:a.bend+(b.bend-a.bend)*w}
}
// Time is measured in 120 Hz ticks relative to the first arm gesture.
function sequence(first,delay,events){
 for(const [j,[tick,id]] of events.entries()){
  assert(Number.isInteger(tick)&&tick>=(j?events[j-1][0]+1:1))
  assert([0,1,2].includes(id))
 }
 assert(Number.isInteger(delay)&&[0,1,2].includes(first))
 const start=Math.max(0,-delay)
 const commands=[[0,first],...events]
 const last=commands.at(-1)
 const end=4*Math.ceil((start+Math.max(720,delay+600,last[0]+4*scenes[last[1]][3]))/4)
 function raw(t){
  const f=t-start
  const clock=[0,0,0,f-delay,f-31,f-57,f-13].map((x,j)=>clamp(x,scenes[j][3]*4))
  const weight=Array(7).fill(1)
  function evaluate(j,now){
   const [when,id]=commands[j]
   const elapsed=now-when
   const age=j===active?0:now-commands[j+1][0]
   const d=clamp(age/172,1)
   const local=elapsed-age+172*(d-d**3+.5*d**4)
   clock[id]=clamp(j?local+92*(1-clamp(local/224,1))**2:local,scenes[id][3]*4)
   const q=combine(id,t,clock,true,false,weight)
   if(j&&id===2)for(const key in q.p)if(!/[ka]$/.test(key))q.p[key][2]-=1.45*q.bend
   if(!j||elapsed>=224)return q
   const w=ease(elapsed/224)
   const next=j===active?0:ease((now-commands[j+1][0])/224)
   const prev=evaluate(j-1,now)
   // Turn the forearm ahead of the torso, preserving a continuous angular blend.
   const turnTicks=224
   const lead=x=>x>=1?1:ease(x+1.85*x*(1-x)**14)
   const newer=lead(age/turnTicks)
   const turn=newer>=1||elapsed>=turnTicks?1:(lead(elapsed/turnTicks)-newer)/(1-newer)
   return crossfade(prev,q,(w-next)/(1-next),turn)
  }
  let j=commands.length-1
  while(j>0&&commands[j][0]>=f)j--
  if(!j){clock[first]=clamp(f,scenes[first][3]*4);return combine(first,t,clock,true,false,weight)}
  const active=j
  const mix=evaluate(j,f)
  return {clock,weight,...combine(first,t,clock,true,false,weight,120|(1<<first),mix)}
 }
 // Solve the previous sample's pressure constraint using only the current pose.
 const frames=[],depths=[],offset=[]
 const depth=p=>({...Object.fromEntries(Object.entries(p).map(([key,[x,y,z]])=>[key,[z,y]])),Lfoot:[-3,38,532],Rfoot:[-3,38,532]})
 function advance(t){
  let q=raw(t),dz=0
  const z=depth(q.p)
  if(q.clock){
   const p=offset[t-1],v=p-offset[t-2]
   const sample=delta=>{
    const r={...z}
    for(const key in q.p)if(!/[ka]$/.test(key))r[key]=[z[key][0]+delta,z[key][1]]
    const i=t-1
    return force(time=>{const k=Math.round(time*120);return k===t?r:depths[k]},i/120)
   }
   const rest=p+.81*v-.009*p
   const read=sample(rest),centre=read.cop
   dz=rest
   if(centre<6.04||centre>28.96){
    const target=Math.max(6.04,Math.min(28.96,centre))
    dz+=(target-centre)/(sample(rest+1).cop-centre)
   }
   if(read.friction>.011||dz!==rest){
    // Friction magnitude is proportional to the absolute horizontal reaction.
    const z0=sample(dz)
    if(z0.friction>.011){
     const gradient=sample(dz+.000001).friction-z0.friction
     const candidate=dz+(.011-z0.friction)*.000001/gradient
     const result=sample(candidate)
     if(result.cop>=6.04&&result.cop<=28.96&&Math.abs(candidate)<5)dz=candidate
    }
   }
   if(Math.abs(dz)<1e-6&&Math.abs(v)<1e-6&&p===0)dz=0
   if(t>end-36)dz*=1-ease((t-end+36)/36)
   if(dz){
    for(const key in q.p)if(!/[ka]$/.test(key))q.p[key][2]+=dz
    q=combine(first,t,q.clock,true,false,q.weight,120|(1<<first),q)
   }
  }
  offset.push(dz);frames.push(q);depths.push(depth(q.p))
 }
 function at(t){
  if(!Number.isInteger(t)||t<0||t>end)throw RangeError('120 Hz tick outside clip')
  while(frames.length<=t)advance(frames.length)
  return frames[t]
 }
 return {at,end,start,offset}
}
const tests=cases.map(([a,b,k,d,s])=>[a,d,b===null?[]:[[k,b]]])
for(let a=0;a<3;a++)for(let step of [6,12,24,42])for(let dir of [1,2]){
 const at=[106,206,310,170][[6,12,24,42].indexOf(step)]
 tests.push([a,dir===1?60:-120,Array.from({length:5},(_,i)=>[at+i*step,(a+(i+1)*dir)%3])])
}
function selected(id){
 const [a,d,ev]=tests[id]
 return ev.length?sequence(a,d,ev):schedule(...cases[id])
}
module.exports={schedule,sequence,selected,synchronous,tests,cases}
if(require.main===module){
const rows=['id,first,delay,events,end,min_gap,pair,tick,bad_ticks,min_left,max_left,margin,min_vertical,max_friction,max_wrist_step,max_load_step']
fs.mkdirSync('finalposes',{recursive:true})
const fix=true
for(const [id,[first,delay,events]] of tests.entries()){
 if(process.argv[2]&& !events.length)continue
 const plan=selected(id)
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
 if(samples.length)fs.writeFileSync('finalposes/'+id+'.json',JSON.stringify({samples,loads}))
 rows.push([id,first,delay,events.length,plan.end,min,pair,tick,bad,L,H,M,Y,F,step,loadstep].join())
}
fs.writeFileSync('summary20.csv',rows.join('\n')+'\n')
}
