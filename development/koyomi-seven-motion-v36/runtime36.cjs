const arcs=require('./arcs33.json')
function terminal(p,commands,j,delay,age){
 if(age<=44||age>=154)return
 const group=arcs[String(commands[0][1])+commands[1][1]+'-'+j]
 if(!group)return
 // Inverse-distance interpolation in the two timing dimensions.
 const weights=group.map(([start,d])=>((commands[1][0]-start)**2+(delay-d)**2+1e-12)**-2)
 const sum=weights.reduce((s,v)=>s+v,0)
 function sample(c,h,k=0){
  const n=Math.floor(110/h)-3,u=(age-44)/h-2
  let y=0
  for(let i=Math.max(0,Math.floor(u)-1);i<=Math.min(n-1,Math.floor(u)+2);i++){
   const a=Math.abs(u-i)
   y+=c[k*n+i]*((2-a)**3-4*Math.max(0,1-a)**3)/6
  }
  return y
 }
 for(let r=0;r<group.length;r++){
  const [,,h,w,a,b,v]=group[r],f=weights[r]/sum
  const x=f*(h===1?a[age-45]:sample(a,h)),z=f*(h===1?b[age-45]:sample(b,h))
  if(age<153){p.Rw[0]+=f*sample(w,1);p.Rw[1]+=f*sample(w,1,1)}
  for(const key in p)if(key!=='Rw'&&!/[ka]$/.test(key)){p[key][0]+=x;p[key][2]+=z}
  if(v.length)for(const key in p)if(key!=="Rw"&&!/^[RL][ka]$/.test(key))p[key][1]+=f*sample(v,1)
  if(b.length>a.length)for(const k of ['Rh','Lh','belt'])p[k][2]+=f*b[109+age-45]
 }
}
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
function crossfade(a,b,w,u,intoBow,gap){
 const p={}
 for(const key in a.p)p[key]=blend3(a.p[key],b.p[key],w)
 // Advance the downward arc, then ease into the new forearm angle.
 const arm=.009*ease(clamp((u-.03)/.24,1))*(1-ease(clamp((u-.82)/.18,1)))+.009*ease(clamp((u-.015)/.29,1))*(1-ease(clamp((u-.72)/.28,1)))+.85*ease(clamp(a.hand-b.hand,1))*u**4*(1-u)**1.5+(.023+.022*ease(clamp(a.hand-b.hand,1)))*(4*u*(1-u))**3+u+(.225+.005*ease(clamp(a.bend,1)))*Math.sin(2*Math.PI*u)/(2*Math.PI)
 const [aa,ra]=polar(a.p),[ab,rb]=polar(b.p),theta=aa+(ab-aa)*arm,r=(ra+(rb-ra)*u)*(1-(.054+.002*ease(clamp(b.hand-2,1)))*(4*u*(1-u))**2)
 const wristX=p.Rw[0]
 p.Rw[0]=p.Re[0]-r*Math.sin(theta)
 p.Rw[1]=p.Re[1]+r*Math.cos(theta)
 // Increase lateral counterbalance when a bow initiates a transition.
 for(const key in p)if(!/[ka]$/.test(key))p[key][0]+=(wristX-p.Rw[0])*(intoBow ? .01235+.004*(1-w)**6-.0006*w**4 : .0115+.00037*w+.0048*w*(1-w)**2*ease(clamp(a.hand-b.hand,1))*ease(clamp((gap-24)/18,1))+.0004*w**4)/.75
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
const releaseEnd=160
const transfer=require('./transfer.json')
// Interpolate depth controls between starting phases. Each cardinal cubic
// tap depends only on elapsed commands and vanishes with two derivatives.
function trunkDepth(profile,commands,active,now,delay){
 if(!profile)return 0
 const [h,taps]=profile
 const start=clamp((commands[1][0]-100)/80,3)
 const shift=clamp((delay+120)/120,2)
 function weight(x){
  const v=Math.max(0,1-Math.abs(x))
  return v*v*(3-2*v)
 }
 let dz=0
 for(const [a,b,n,k,value] of taps){
  if(n>=active)continue
  const age=now-commands[n+1][0]
  if(age<=0||age>=releaseEnd)continue
  const u=Math.abs(age/h-k-2)
  if(u>=2)continue
  const basis=((2-u)**3-4*Math.max(0,1-u)**3)/6
  dz+=value*basis*weight(start-a)*weight(shift-b)
 }
 return dz
}
const pressure=require('./depth.json')
const curves=require('./curves.json')
// Compact C2 displacements, sampled at 120 Hz. Each input adds a pulse
// without anticipating later commands. All pulses end by tick 160.
function pulse(t){return Math.abs(t)<16?(1-(t/16)**2)**3:0}
function offsetAt(coeff,start,age,count,first){
 let sum=0
 for(let k=0;k<count;k++)sum+=coeff[start+k]*pulse(age-first-8*k)
 return sum
}
// Distribute four ticks of advance after the initial response.
function tail(t,start){
 return t+(164-releaseEnd)*ease(clamp((t-start)/(140-start),1))
}
function phase(t){
 if(t>=releaseEnd)return 1
 t=tail(t,36)
 return (t+60*(t/164)**2.66)/224
}
function rotation(t,gap,from,to){
 if(t>=releaseEnd)return 1
 t=gap>60&&from===2&&to===0?t+4*ease(clamp((t-31)/35,1)):tail(t,76)
 t+=28*clamp((t-126)/38,1)**3
 const x=t/192
 const target=x+1.05*x*x*(1-x)**2*(1-2*x)
 // Spread the turn when two requests fall inside a 100 ms window.
 const span=42+8*ease(clamp((12-gap)/6,1))
 return t/224+(target-t/224)*ease(clamp((t-13)/span,1))
}
// Commands are sampled at 120 Hz. Within a tick the last command wins.
// Preserve all earlier times even when the stream is extended.
function normalize(events){
 const sorted=events.map(([t,id])=>{
  if(!Number.isSafeInteger(t)||t<0||![0,1,2].includes(id))throw RangeError('invalid arm command')
  return [t,id]
 }).sort((a,b)=>a[0]-b[0])
 return sorted.filter(([t],i)=>t!==sorted[i+1]?.[0])
}
function sequence(first,delay,input){
 const events=normalize(input)
 if(!events.length)return planned(first,delay,events)
 const [when,id]=events[0],key=''+first+id
 // For calibrated transfer offsets keep the single-cut controller at any phase.
 const single=when>0&&Object.entries(arcs).some(([k,rows])=>k.endsWith('-1')&&rows.some(([,d])=>d===delay))
 const burst=arcs[key+'-5']?.some(([s,d])=>s===when&&d===delay)
 let n=single||burst?1:0
 // The short-burst profiles cover short changes before terminal correction.
 if(burst)while(n<Math.min(5,events.length)){
  const dt=events[n][0]-events[n-1][0]
  if(dt>42||dt<6||dt!==events[1][0]-when)break
  n++
 }
 if(n===events.length)return planned(first,delay,events)
 const base=planned(first,delay,events.slice(0,n)),start=base.start
 const last=events.at(-1),end=4*Math.ceil((start+Math.max(720,delay+600,last[0]+4*scenes[last[1]][3]))/4)
 const frames=[],offset=[]
 let cursor=n
 function step(t){
  const f=t-start
  while(cursor<events.length&&events[cursor][0]<f)cursor++
  if(cursor===n){const q=base.at(Math.min(t,base.end));offset.push(base.offset[t]??0);return q}
  let j=cursor-1
  while(j>n&&f-events[j][0]<153)j--
  let a=f-events[j][0]<153?base.at(Math.min(t,base.end)):null
  let angular=0,m2=a?a.bend*a.bend:0
  for(;j<cursor;j++){
   const [at,id]=events[j],age=f-at
   const b=base.goal(t,age,id)
   if(!a||age>=153){a=b;m2=b.bend**2;continue}
   const c=x=>{
    const h=30,r=Math.min(x,154-x),t=x<=77?r:Math.max(0,r-1+ease(clamp((r-1)/18,1))),v=t<h?t*t/(2*h):t-h/2
    return x<=77?v/(154-h):1-v/(154-h)
   }
   const next=j+1===cursor?0:c(f-events[j+1][0])
   const u=(c(age)-next)/(1-next)
   m2+=(b.bend*b.bend-m2)*u
   const p={}
   for(const k in a.p)p[k]=blend3(a.p[k],b.p[k],u)
   const [aa,ra]=polar(a.p),[ab,rb]=polar(b.p)
   angular=(1-u)*(angular+u*(ab-aa)**2)
   const angle=aa+(ab-aa)*u,r=ra+(rb-ra)*u
   const old=p.Rw[0]
   p.Rw[0]=p.Re[0]-r*Math.sin(angle)
   p.Rw[1]=p.Re[1]+r*Math.cos(angle)
   for(const k in p)if(!/^[RL][ak]$/.test(k))p[k][0]+=(old-p.Rw[0])*.0115/.75
   const mix={p,hand:a.hand+(b.hand-a.hand)*u,bend:a.bend+(b.bend-a.bend)*u}
   a={...b,...combine(id,t,b.clock,true,false,b.weight,120|(1<<id),mix)}
  }
  const inward=.075*angular
  const rx=(a.p.Re[0]-a.p.Rw[0])*inward
  a.p.Rw[0]+=rx;a.p.Rw[1]+=(a.p.Re[1]-a.p.Rw[1])*inward
  for(const k in a.p)if(!/^[RL][ak]$/.test(k))a.p[k][0]-=rx*.0115/.75
  const slack=4*(m2-a.bend**2)
  a.p.head[1]-=3*slack;a.p.head[2]+=6*slack
  a.p.Lw[2]+=12*slack
  for(const k in a.p)if(!/^[RL][ak]$/.test(k))a.p[k][2]-=slack*(6*.13+12*.0115)/.75
  for(const [side,sign] of [['R',-1],['L',1]]){
   a.p[side+'s'][0]+=sign*3*slack
   a.p[side+'e'][0]+=sign*3*slack
   a.p[side+'w'][0]+=sign*4*slack
  }
  a={...a,...combine(events[cursor-1][1],t,a.clock,true,false,a.weight,120|(1<<events[cursor-1][1]),a)}
  offset.push(0);return a
 }
 function at(t){
  if(!Number.isInteger(t)||t<0||t>end)throw RangeError('120 Hz tick outside clip')
  while(frames.length<=t)frames.push(step(frames.length))
  return frames[t]
 }
 return {at,start,end,offset}
}
function planned(first,delay,events){
 for(const [j,[tick,id]] of events.entries()){
  assert(Number.isInteger(tick)&&tick>=(j?events[j-1][0]+1:1))
  assert([0,1,2].includes(id))
 }
 assert(Number.isInteger(delay)&&[0,1,2].includes(first))
 const start=Math.max(0,-delay)
 const commands=[[0,first],...events]
 const last=commands.at(-1)
 const end=4*Math.ceil((start+Math.max(720,delay+600,last[0]+4*scenes[last[1]][3]))/4)
 function raw(t,j,incoming=false){
  const f=t-start
  const clock=[0,0,0,f-delay,f-31,f-57,f-13].map((x,j)=>clamp(x,scenes[j][3]*4))
  const weight=Array(7).fill(1)
  function evaluate(j,now){
   const [when,id]=commands[j]
   const elapsed=now-when
   const age=j===active?0:now-commands[j+1][0]
   const d=clamp(age/172,1)
   const travel=172*(d-d**3+.5*d**4)
   const local=elapsed-age+travel*(id===2?1-.74*(1-ease(clamp((elapsed-age-268)/28,1)))*(travel/86)*(1-travel/86):1)
   clock[id]=clamp(j?local+92*(1-clamp(local/224,1))**2:local,scenes[id][3]*4)
   const q=combine(id,t,clock,true,false,weight)
   if(j&&id===2)for(const key in q.p)if(!/[ka]$/.test(key))q.p[key][2]-=3.6*q.bend
   if(j&&id!==2)for(const key in q.p)if(!/[ka]$/.test(key))q.p[key][2]+=(11.18-1.03*ease(clamp((local-170)/130,1)))*(1-ease(clamp((local-210)/180,1)))
   if(incoming||!j||elapsed>=releaseEnd)return q
   const w=ease(phase(elapsed))
   const next=j===active?0:ease(phase(age))
   const prev=evaluate(j-1,now)
   // Turn the forearm ahead of the torso, preserving a continuous angular blend.
   const gain=i=>i===1?1.85:2.17+(.26+(i===2?.17:i===3?.06:0)+(i>=4?.16:0))*ease(clamp((commands[i][0]-commands[i-1][0]-12)/15,1))
   const lead=x=>x>=1?1:ease(x+gain(j)*x*(1-x)**14)
   // Normalize against the incoming command’s actual turn curve.
   const r=j===active?0:rotation(age,commands[j+1][0]-when,id,commands[j+1][1])
   const newer=j===active?0:ease(r+gain(j+1)*r*(1-r)**14)
   const turn=newer>=1||elapsed>=releaseEnd?1:clamp((lead(rotation(elapsed,when-commands[j-1][0],commands[j-1][1],id))-newer)/(1-newer),1)
   return crossfade(prev,q,(w-next)/(1-next),turn,j===1&&id===2,when-commands[j-1][0])
  }

  if(!j){clock[first]=clamp(f,scenes[first][3]*4);return combine(first,t,clock,true,false,weight)}
  const active=j
  const mix=evaluate(j,f)
  if(incoming)return {clock,weight,...combine(first,t,clock,true,false,weight,120|(1<<first),mix)}
  // Ease lateral travel during the brisk weight transfer, without moving the feet.
  const soften=ease(clamp((commands[1][0]-delay-226)/24,1))*(1-ease(clamp((commands[1][0]-delay-270)/30,1)))*.019*ease(clamp((f-commands[1][0])/59,1))*(1-ease(clamp((f-commands[1][0]-68)/(releaseEnd-68),1)))
  // Ease the lateral acceleration near the midpoint of a simultaneous transfer.
  const u=(clock[3]-300)/50
  let overlap=0
  for(let i=2;i<=j;i++){
   const age=f-commands[i][0]
   overlap+=ease(clamp(age/45,1))*(1-ease(clamp((age-115)/45,1)))
  }
  const trim=Math.abs(u)<1?-.09*u*(1-u*u)**4*Math.tanh(overlap):0
  const lateral=cache[3][clock[3]].p.Rh[0]-idle.Rh[0]
  for(const key in mix.p)if(!/[ka]$/.test(key))mix.p[key][0]-=soften*lateral+trim
  return {clock,weight,...combine(first,t,clock,true,false,weight,120|(1<<first),mix)}
 }

 const applied=[],frames=[],depths=[],offset=[]
 const depth=p=>({...Object.fromEntries(Object.entries(p).map(([key,[x,y,z]])=>[key,[z,y]])),Lfoot:[-3,38,532],Rfoot:[-3,38,532]})
 // Turn inward while slowing a fast vertical sweep. Compensate the wrist moment.
 let previous=null,dx=0,dy=0
 function steer(t,j){
  let q=raw(t,j)
  const wrist=q.p.Rw.slice()
  if(previous&&q.clock){
   const vx=wrist[0]-previous[0],vy=wrist[1]-previous[1],vz=wrist[2]-previous[2]
   const speed=Math.hypot(vx,vy,vz)
   const excess=vy>0?Math.max(0,speed-2.118):0
   dx=.99*dx+2.45*excess*vy/(speed||1)
   dy=.99*dy-1.42*excess*vy/(speed||1)
   const age=t-start-commands[j][0]
   const decay=age>=releaseEnd?0:1-ease(clamp(Math.max(0,age-60)/(releaseEnd-60),1))
   dx*=decay;dy*=decay
   if(dx||dy){
    q.p.Rw[0]+=dx;q.p.Rw[1]+=dy
    for(const key in q.p)if(!/[ka]$/.test(key)){
     q.p[key][0]-=dx*.0115/.75;q.p[key][1]-=dy*.0115/.75
    }
    q={...q,...combine(first,t,q.clock,true,false,q.weight,120|(1<<first),q)}
   }
  }
  previous=wrist
  return q
 }
 // Predict only the current command. Solve for depth accelerations whose
 // two terminal samples are zero. A later command replaces the prediction.
 let path=[]
 function predict(t,j){
  const n=releaseEnd, z=[depths[t-2],depths[t-1]]
  let point=previous,x=dx,y=dy
  for(let h=1;h<=n+1;h++){
   const q=steer(t+h-1,j)
   z.push(depth(q.p))
  }
  previous=point;dx=x;dy=y
  const shift=(p,s)=>Object.fromEntries(Object.entries(p).map(([k,v])=>[k,v.length===3||/[ka]$/.test(k)?v:[v[0]+s,v[1]]]))
  z[0]=shift(z[0],-offset[t-2]);z[1]=shift(z[1],-offset[t-1])
  const fix=true,rows=[]
  for(let i=0;i<=n;i++){
   const k=t+i-1
   const sample=(a,b)=>force(time=>{
    const r=Math.round(time*120)
    if(!r)return depths[0]
    if(r===k)return a?shift(z[i+1],a):z[i+1]
    if(r===k+1)return b?shift(z[i+2],b):z[i+2]
    return z[i]
   },k/120)
   const p=sample(0,0),g=sample(0,1).cop-p.cop
   const a=(p.cop-sample(1,0).cop)/g
   const l=(28.955-p.cop)/g,h=(6.045-p.cop)/g
   const fg=sample(0,1).friction**2-sample(0,-1).friction**2
   const slope2=sample(0,1).friction**2-p.friction**2-fg/2
   const bias=-fg/(4*slope2)
   const radius=.0082/Math.sqrt(slope2)
   rows.push({a,l,h,u:0,preferred:Math.sign(bias)*Math.max(0,Math.abs(bias)-radius)})
  }
  function trace(){
   const o=[offset[t-2],offset[t-1]]
   for(const {a,u} of rows)o.push(a*o.at(-1)-o.at(-2)+u)
   return o.slice(2)
  }
  // Sensitivity of final displacement and velocity to each acceleration.
  let x0=1,x1=0,y0=0,y1=1
  for(let i=n;i>=0;i--){
   const r=rows[i]
   r.x=x0/n;r.y=y0/n
   ;[x0,x1]=[x0*r.a+x1,-x0]
   ;[y0,y1]=[y0*r.a+y1,-y0]
  }
  let s=0,v=0
  for(let k=0;k<40;k++){
   let aa=0,ab=0,bb=0
   for(const r of rows){
    const c=r.preferred+s*r.x+v*r.y
    r.u=Math.max(r.l,Math.min(r.h,c))
    if(c===r.u){aa+=r.x*r.x;ab+=r.x*r.y;bb+=r.y*r.y}
   }
   const o=trace(),e=o[n]/n,f=o[n-1]/n
   if(Math.max(Math.abs(e),Math.abs(f))<1e-10){
    o[n]=o[n-1]=0;return o
   }
   const det=aa*bb-ab*ab
   if(det<1e-14)break
   s-=(e*bb-f*ab)/det;v-=(f*aa-e*ab)/det
  }
  throw Error('pressure infeasible '+j+' '+t)
 }
 function advance(t){
  let j=commands.length-1
  while(j>0&&commands[j][0]>=t-start)j--
  const age=t-start-commands[j][0]
  if(j&&age===1)path=predict(t,j)
  let q=steer(t,j)
  const dz=j&&age<releaseEnd?path[age-1]:0
  if(dz){
   for(const key in q.p)if(!/[ka]$/.test(key))q.p[key][2]+=dz
   q={...q,...combine(first,t,q.clock,true,false,q.weight,120|(1<<first),q)}
  }
  depths.push(depth(q.p))
  if(j){
   const name=String(first)+commands[1][1],model=curves[name]
   const elapsed=t-start-commands[1][0]
   let lateral=.0006*pulse(q.clock[3]-459)*ease(clamp(elapsed/50,1))
   let x=0,y=0
   if(model){
    const [[wx,wy],body]=model
    const returning=name==='21'?clamp((commands[1][0]-140)/80,1):0
    for(let n=0;n<Math.min(j,5);n++){
     const age=t-start-commands[n+1][0]
     if(age>=releaseEnd)continue
     if(n<2){
      x+=offsetAt(wx,n*13,age,13,48)
      y+=offsetAt(wy,n*13,age,13,48)
     }
     lateral+=(1-returning)*offsetAt(body,n*17,age,17,16)
     if(returning)lateral+=returning*offsetAt(body,85+n*17,age,17,16)
    }
   }
   // Redistribute sagittal moments through the trunk without moving the
   // planted feet or adding speed to the right wrist.
   let z=0
   if(pressure[name]){
    const [mode,depthCurve]=pressure[name]
    const phase=clamp((commands[1][0]-100)/120,2)
    for(let n=0;n<Math.min(j,5);n++){
     const age=t-start-commands[n+1][0]
     if(age>=releaseEnd)continue
     for(let b=0;b<(mode?3:1);b++){
      const mix=mode?Math.max(0,1-Math.abs(phase-b)):1
      for(let k=0;k<18;k++)z+=mix*depthCurve[b*90+n*18+k]*pulse((age-12-8*k)*4/3)
     }
    }
   }
   z+=trunkDepth(transfer[name],commands,j,t-start,delay)
   if(x||y||lateral||z){
    q.p.Rw[0]+=x;q.p.Rw[1]+=y
    for(const key in q.p)if(key!=='Rw'&&!/[ka]$/.test(key)){q.p[key][0]+=lateral;q.p[key][2]+=z}
    q={...q,...combine(first,t,q.clock,true,false,q.weight,120|(1<<first),q)}
   }
  }
  let remaining=dz
  if(j&&age>138){
   const u=ease(clamp((age-138)/16,1)),goal=raw(t,j,true)
   for(const key in goal.p)if(key!=="Rw"&&!/[ka]$/.test(key))goal.p[key][0]+=.0006*pulse(goal.clock[3]-459)+.00017*(1-ease(clamp((age-164)/26,1)))*pulse((goal.clock[3]-349)*2)+.000023*(1-ease(clamp((age-164)/26,1)))*pulse((goal.clock[3]-351)*16/6)
   if(age>=154){q={...goal,...combine(first,t,goal.clock,true,false,goal.weight,120|(1<<first),goal)};remaining=0}
   else {
    for(const key in q.p)if(key==="neck"||!/[ka]$/.test(key))q.p[key]=blend3(q.p[key],goal.p[key],key==="Rw"?ease(clamp((age-138)/15,1)):u)
    q.hand+=(goal.hand-q.hand)*u;q.bend+=(goal.bend-q.bend)*u
    remaining*=1-u
    q={...q,...combine(first,t,q.clock,true,false,q.weight,120|(1<<first),q)}
   }
  }
  if(j&&age>44&&age<154){
   terminal(q.p,commands,j,delay,age)
   q={...q,...combine(first,t,q.clock,true,false,q.weight,120|(1<<first),q)}
  }
  if(j&&age>=154){
   dx=dy=0;previous=q.p.Rw.slice()
   depths[t]=depth(q.p)
   if(age===154){depths[t-1]=depth(raw(t-1,j,true).p);offset[t-1]=0}
  }
  applied.push(remaining);offset.push(j&&age>=154?0:dz);frames.push(q)
 }
 function at(t){
  if(!Number.isInteger(t)||t<0||t>end)throw RangeError('120 Hz tick outside clip')
  while(frames.length<=t)advance(frames.length)
  return frames[t]
 }
 function goal(t,age,id){
   const f=t-start,clock=[0,0,0,f-delay,f-31,f-57,f-13].map((x,j)=>clamp(x,scenes[j][3]*4)),weight=Array(7).fill(1)
   clock[id]=clamp(age+92*(1-clamp(age/224,1))**2,scenes[id][3]*4)
   const goal={clock,weight,...combine(id,t,clock,true,false,weight)}
   for(const key in goal.p)if(!/[ka]$/.test(key))goal.p[key][2]+=id===2?-3.6*goal.bend:(11.18-1.03*ease(clamp((age-170)/130,1)))*(1-ease(clamp((age-210)/180,1)))
   for(const key in goal.p)if(key!=="Rw"&&!/[ka]$/.test(key))goal.p[key][0]+=.0006*pulse(goal.clock[3]-459)+.00017*(1-ease(clamp((age-164)/26,1)))*pulse((goal.clock[3]-349)*2)+.000023*(1-ease(clamp((age-164)/26,1)))*pulse((goal.clock[3]-351)*16/6)
   return {...goal,...combine(id,t,clock,true,false,weight,120|(1<<id),goal)}
 }
 return {at,end,start,offset:applied,goal}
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
// Optional events [tick, channel, gain]. Continuous source clocks, 0=mute, 1=restore.
const ranges=require('./ranges35.json')
const offsets=require('./offset35.json')
function playback(first,delay,arms,changes=[],solution=null){
 if(solution===null){
  const predict=require('./predict.cjs')
  const input=predict(first,delay,arms,changes)
  solution=!input.length?{}:JSON.parse(require('node:child_process').execFileSync(process.env.PYTHON||'python3',[__dirname+'/plan36.py'],{input:JSON.stringify(input),maxBuffer:64*1024*1024}))
 }

 const plan=sequence(first,delay,arms)
 const commands=normalize(arms)
 function adjustment(t){
  const f=t-plan.start,a=commands.filter(v=>v[0]<f),c=changes.filter(v=>v[0]<f)
  const age=a.length?f-a.at(-1)[0]:0
  const key=JSON.stringify(age>=153?[-1,delay,a.slice(-1),c]:[first,delay,a,c])
  if(age>=153 || t<=ranges[key])return offsets[key]?.[t]
  // Continue briefly from the last known position and velocity on a new branch.
  for(let h=1;h<24&&h<=t;h++){
   const x=a.filter(v=>v[0]<f-h),y=c.filter(v=>v[0]<f-h)
   if(x.length&&f-h-x.at(-1)[0]>=153)break
   const prefix=JSON.stringify([first,delay,x,y])
   if(!(t-h<=ranges[prefix]))continue
   const q=offsets[prefix]?.[t-h]
   if(!q)return
   const prev=offsets[prefix]?.[t-h-1]||q,u=h/24
   return q.map((v,j)=>(1-u)**2*((1+2*u)*v+h*(v-prev[j])))
  }
 }
 const lanes=[[],[],[],[],[],[],[]]
 for(const [t,id,gain] of changes.slice().sort((a,b)=>a[0]-b[0])){
  if(!Number.isSafeInteger(t)||t<0||![3,4,5,6].includes(id)||!(Number.isFinite(gain)&&gain>=0&&gain<=1))throw RangeError('invalid channel event')
  if(lanes[id].at(-1)?.[0]===t)lanes[id].pop()
  lanes[id].push([t,gain])
 }
 function at(t){
  const a=plan.at(t),f=t-plan.start
  const weights=Array(7).fill(1)
  for(let i=3;i<7;i++){
   let last=1
   for(const [tick,v] of lanes[i]){
    if(tick>=f)break
    weights[i]+=(v-last)*ease(clamp((f-tick)/154,1))
    last=v
   }
   weights[i]=clamp(weights[i],1)
  }
  const delta=adjustment(t),fix=solution[t]
  if(!fix&&!delta&&weights.every(x=>x===1))return a
  const clock=[0,0,0,f-delay,f-31,f-57,f-13].map((x,j)=>clamp(x,scenes[j][3]*4))
  const p={}
  for(const k in a.p){
   p[k]=a.p[k].slice()
   for(let i=3;i<7;i++)for(let d=0;d<3;d++)p[k][d]+=(weights[i]-1)*(cache[i][clock[i]].p[k][d]-idle[k][d])
  }
  if(delta){
   for(const k in p){
    if(/[ka]$/.test(k))continue
    if(k==='Rw'){for(let j=0;j<3;j++)p[k][j]+=delta[j]}
    else {
     for(let j=0;j<3;j++)p[k][j]-=delta[j]*1.15/73.85
     p[k][0]+=delta[3];p[k][2]+=delta[4]
    }
   }
  }
  if(fix)for(const k in p){
   if(/[ka]$/.test(k))continue
   for(let j=0;j<3;j++)p[k][j]+=fix[j]*(k==='Rw'?1:-1.15/73.85)
   if(k!=='Rw'){p[k][0]+=fix[3];p[k][2]+=fix[4]}
   if(['Rh','Lh','belt'].includes(k))p[k][2]+=fix[5]
  }
  return {...a,...combine(first,t,clock,true,false,weights,120|(1<<first),{...a,p})}
 }
 return {...plan,at}
}

module.exports={pairs,parts,playback,normalize,schedule,sequence,selected,synchronous,tests,cases}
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
fs.writeFileSync('summary36.csv',rows.join('\n')+'\n')
}
