const rightNames=['Rdigit0','Rdigit1','Rdigit2','Rdigit3','Rthumb'],leftNames=['Ldigit0','Ldigit1','Ldigit2','Ldigit3']
const steer=require('./steer49.cjs')
const {solve}=require('./hand49.cjs')
Object.assign(global,require('./timing.js'),{anchors:require('./anchors.js'),art:require('./landmarks.js')},require('./move.js'))
const {space,gap,norm3,blend3}=require('./solid.js')
const add3=(a,x,y,z)=>[a[0]+x,a[1]+y,a[2]+z]
// Evaluate the two required samples for each arm. Independent channels
// retain the full 120 Hz clock. No fitting or external process in next().
// Retain all three weight-shift extrema. Redistribute the idle holds over
// the three quintic transitions without changing the 600-tick duration.
function balanceFrame(k){
 if(k<170)return (18+k*138/170)/4
 if(k<420)return (192+(k-170)*206.4/250)/4
 return (426+(k-420)*144/180)/4
}
const cache=scenes.map((s,i)=>Array.from({length:s[3]*4+1},(_,k)=>
 i<3 && k!==0 && k!==2*s[3]?null:space(i,i===3 ? balanceFrame(k) : k/4)))
const idle=cache[0][0].p
// Integer-clock samples only. Fractional sampling still uses control().
const envelopes=cache.map((row,i)=>i<4?null:Float64Array.from(row,(_,k)=>control(i,k/4)))

const clamp=(x,n)=>Math.min(n,Math.max(0,x))
let connections
function combine(i,k,clock,fix,sync,weights,mask=120|(1<<i),mix=null,view=null){
 const get=j=>Number.isInteger(clock[j])?cache[j][clock[j]].p:space(j,clock[j]/4).p
 const value=j=>j<7 && mask&(1<<j)?(mix&&j>=4?envelopes[j][clock[j]]:control(j,clock[j]/4))*weights[j]:0
 let p,bend,roll
 if(mix){p=mix.p;bend=mix.bend;roll=mix.hand}
 else {
 const q=Array.from({length:7},(_,j)=>mask&(1<<j)?get(j):idle)
 const u=value(i)
 p={}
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
 bend=i===2?u:0;roll=i<2?u*(i===0?Math.PI-.15:Math.PI*.52):0
 }
 const hip=blend3(p.Rh,p.Lh),s=blend3(p.Rs,p.Ls)
 const explain=mix?mix.explain:value(1)
 const right=solve(p,.105*(1-bend)+roll,explain,view,!!mix)
 const shapes=[],seams=connections||new Set()
 function part(id,a,b,r,links=''){
  shapes.push({id,a,b,r})
  if(!connections)for(let k of links.split(' ').filter(Boolean))seams.add([k,id].sort().join(':'))
 }
 part('skull',add3(p.head,0,-6,0),add3(p.head,0,6,0),35)
 // Front facial envelope rotates with yaw and bends down when bowing.
 const yaw=value(4)*Math.PI/4,pitch=bend*.67
 const cp=Math.cos(pitch),sp=Math.sin(pitch),cy=Math.cos(yaw),sy=Math.sin(yaw)
 function facial(y,z){
  const forward=z*cp-y*sp
  return add3(p.head,forward*sy,y*cp+z*sp,forward*cy)
 }
 part('nose',facial(5,30),facial(8,36),3,'skull')
 part('jaw',facial(20,25),facial(24+(value(5)*4),22),10,'skull')
 part('neck',p.head,s,11,'skull')
 part('chest',blend3(s,hip,.145),blend3(s,hip,.41),29+(value(6)),'neck')
 part('shoulders',p.Rs,p.Ls,13,'chest neck')
 part('waist',blend3(s,hip,.41),hip,25,'chest')
 part('pelvis',blend3(p.Rh,p.Lh,.28),blend3(p.Rh,p.Lh,.72),24,'waist')
 {
  const sign=-1
  let a=p.Ra,k=p.Rk,h=blend3(p.Rh,hip,.47),shoulder=p.Rs,e=p.Re,w=p.Rw
  h[0]+=sign*1.65
  const aboveKnee=blend3(h,k,.69)
  part('Rthigh',h,aboveKnee,20,'pelvis waist')
  part('Rknee',aboveKnee,k,15,'Rthigh')
  part('Rshin',k,a,13,'Rknee')
  part('Rheel',a,[a[0],518,0],13,'Rshin')
  part('Rsole',[a[0],518,-3],[a[0]+sign*5,518,38],14,'Rheel')

   part('Rupper',shoulder,right.elbow,13,'chest shoulders')
   part('Rsleeve',shoulder,blend3(shoulder,right.elbow,.45),16,'shoulders chest Rupper')
   part('Rfore',right.elbow,right.wrist,10,'Rupper')
   part('Rpalm',right.wrist,right.palm,9,'Rfore')
   for(let k=0;k<5;k++){
    const v=right.digits[k]
    part(rightNames[k],v[0],v[1],v[2],'Rpalm')
   }
 }
 {
  const sign=1
  let a=p.La,k=p.Lk,h=blend3(p.Lh,hip,.47),shoulder=p.Ls,e=p.Le,w=p.Lw
  h[0]+=sign*1.65
  const aboveKnee=blend3(h,k,.69)
  part('Lthigh',h,aboveKnee,20,'pelvis waist')
  part('Lknee',aboveKnee,k,15,'Lthigh')
  part('Lshin',k,a,13,'Lknee')
  part('Lheel',a,[a[0],518,0],13,'Lshin')
  part('Lsole',[a[0],518,-3],[a[0]+sign*5,518,38],14,'Lheel')
  part('Lupper',shoulder,e,13,'chest shoulders')
  part('Lsleeve',shoulder,blend3(shoulder,e,.45),16,'shoulders chest Lupper')
  part('Lfore',e,w,10,'Lupper')
  let angle=-sign*.105*(1-bend)+0
  const ca=Math.cos(angle),sa=Math.sin(angle)
  function hand(x,y,z=0){return add3(w,x*ca-y*sa,x*sa+y*ca,z)}
  part('Lpalm',w,hand(0,22),9,'Lfore')
  for(let d=0;d<4;d++){
   let x=(d-1.5)*5.05
   part(leftNames[d],hand(x,26),hand(x*1.08-sign*.65,[46,53,51,44][d]),2.32,'Lpalm')
  }
  part('Lthumb',hand(-sign*7,13),hand(-sign*13,24),2.8,'Lpalm')
 }
 if(!connections)connections=seams
 return {shapes,seams:mix?sharedSeams:new Set(seams),p,bend,hand:roll,explain,right}
}
const initial=combine(0,0,Array(7).fill(0),true,false,Array(7).fill(1),1)
const seams=initial.seams,parts=initial.shapes.map(x=>x.id)
const sharedSeams=Object.freeze({has:k=>connections.has(k),size:connections.size,[Symbol.iterator]:()=>connections.values()})
const pairs=parts.flatMap((a,i)=>parts.slice(0,i).flatMap((b,j)=>seams.has([a,b].sort().join(':'))?[]:[[i,j]]))

function polar(p){
 const [x,y]=p.Rw.map((v,k)=>v-p.Re[k])
 let a=Math.atan2(-x,y)
 if(a<-1.3)a+=2*Math.PI
 return [a,Math.hypot(x,y)]
}
function normalize(events){
 const sorted=events.map(([t,id])=>{
  if(!Number.isSafeInteger(t)||t<0||![0,1,2].includes(id))throw RangeError('invalid arm command')
  return [t,id]
 }).sort((a,b)=>a[0]-b[0])
 return sorted.filter(([t],i)=>t!==sorted[i+1]?.[0])
}
// Finite impulse response. Each request replaces the source of future samples.
// The kernel spans exactly 154 samples and is normalized including both ends.
const duration=154
const kernel=Array.from({length:duration},(_,i)=>{
 const h=Math.min(i+.5,duration-.5-i),r=44,b=9
 return h<b?h*h/(2*b*r):h<r?(h-b/2)/r:h<r+b?1-(r+b-h)**2/(2*b*r):1
})
const total=kernel.reduce((a,b)=>a+b)
for(let j=0;j<duration;j++)kernel[j]/=total
const channel=Float64Array.from(kernel,(_,i)=>{
 const phase=x=>x*x*x*(10-15*x+6*x*x)
 return phase((i+1)/duration)-phase(i/duration)
})
// Preview only the known lateral movement, never future inputs.
const advance=require('./advance49.json')
const renewal=require('./renewal49.json')
const {steps,pulse,knots,release,entry,earlyExit,rapid,settle,lower}=require('./control49.json')
const waves=Array.from({length:8},(_,n)=>{
 const z=kernel.map((h,i)=>h*Math.cos((i+.5)*(n+1)*Math.PI/duration))
 const sum=z.reduce((x,y)=>x+y)
 return z.map((x,i)=>x-kernel[i]*sum)
})
const shift=cache[3].map(q=>q.p.belt[0]-idle.belt[0])
// Fixed convolution when the auxiliary channels have no external updates.
// Precompute isolated contiguous intervals in tap order. For a second
// interval of the same arm, continue the sum one tap at a time.
const segments=new Float64Array(duration*(duration+1)*9)
for(let lo=0;lo<duration;lo++){
 let h=0
 const e=new Float64Array(8)
 for(let hi=lo+1;hi<=duration;hi++){
  const offset=(lo*(duration+1)+hi)*9
  h+=kernel[hi-1];segments[offset]=h
  for(let j=0;j<8;j++)segments[offset+1+j]=(e[j]+=waves[j][hi-1])
 }
}
const steadyGain=channel.reduce((x,y)=>x+y,0)
const steadyShift=Array.from({length:shift.length+154},(_,j)=>{
 let x=0
 for(let i=0;i<duration;i++)x+=channel[i]*shift[clamp(j-i,shift.length-1)]
 return x
})
const ones=Array(7).fill(1)
const apex=[0,1,2].map(i=>{
 let c=Array(7).fill(0);c[i]=scenes[i][3]*2
 const q=combine(i,0,c,true,false,ones,1<<i)
 return {...q,polar:polar(q.p)}
})
const keys=Object.keys(idle),rest=polar(idle)
function stream(first,delay,view=null){
 if(!Number.isInteger(first)||first<0||first>2||!Number.isSafeInteger(delay))throw RangeError('initial state')
 const start=Math.max(0,-delay)
 const spans=[]
 let custom=false,t=0,when=0,id=first
 const gains=ones.slice(),target=ones.slice(),lanes=Array.from({length:7},()=>new Float64Array(duration).fill(1))
 const ext=new Float64Array(8),weights=[0,0,0],reach=new Float64Array(duration)
 // Two short-lived corrections. Both expire before update 153.
 const wrist=new Float64Array(duration),counter=new Float64Array(duration)
 function schedule(key,ratio){
  if(!ratio)return
  const [z,c]=advance[key]
  for(let i=0;i<z.length;i++){
   const slot=(t+1+i)%duration
   wrist[slot]+=ratio*z[i];counter[slot]+=ratio*c[i]
  }
 }
 const gain=Math.max(0,1-Math.abs(delay)/18)**2
 function inject(curve,weight){
  if(weight)for(let j=0;j<curve.length;j++)reach[(t+1+j)%duration]+=curve[j]*weight
 }
 function next(input=null,updates=[]){
  const f=t-start
  if(input!==null){
   if(f<0||!Number.isInteger(input)||input<0||input>2)throw RangeError('arm')
   // A finite residual for the arm that is leaving. Interpolate by
   // elapsed command time. Endpoints of each curve are exactly zero.
   const elapsed=f-when
   if(id===1 && elapsed>0 && elapsed<180){
    const h=elapsed/30,i=Math.floor(h),fade=Math.min(1,(180-elapsed)/20)
    schedule('out'+input+'_'+i,fade*(1-h+i))
    schedule('out'+input+'_'+(i+1),fade*(h-i))
   }
   if(id===1 && elapsed>0 && elapsed<knots[knots.length-1]){
    let j=1
    while(knots[j]<elapsed)j++
    const a=(elapsed-knots[j-1])/(knots[j]-knots[j-1])
    if(when===0 && gain){
     inject(earlyExit[j-1][input],gain*(1-a))
     inject(earlyExit[j][input],gain*a)
    }
    const left=release[j-1][input],right=release[j][input]
    // On a renewed hold, bridge to the new rise without dropping the
    // forearm. Taper short repetitions to bound accumulated corrections.
    const bridge=input===1 && elapsed<renewal.length ? renewal[elapsed] : null
    for(let h=1;h<duration;h++){
     reach[(t+h)%duration]+=(1-a)*left[h-1]+a*right[h-1]+(bridge?bridge[h-1]:0)
    }
   }
   if(elapsed>0 && elapsed<duration)inject(rapid[input],1-elapsed/duration)
   when=f;id=input
  }
  for(const [i,v] of updates){
   if(!Number.isInteger(i)||i<3||i>6||!Number.isFinite(v)||v<0||v>1)throw RangeError('channel')
   target[i]=v;custom=true
  }
  const pos=t%duration,age=f-when
  let transfer=0
  ext.fill(0)
  const weight=weights.fill(0)
  // Local accumulators keep the original summation order for each channel.
  let w0=0,w1=0,w2=0,g3=0,g4=0,g5=0,g6=0
  if(!custom){
   transfer=steadyShift[clamp(f-delay+77,steadyShift.length-1)]
   g3=g4=g5=g6=steadyGain
  }else for(let i=0,k=pos;i<duration;i++){
   if(--k<0)k=duration-1
   const c=channel[i]
   transfer+=c*lanes[3][k]*shift[clamp(f-delay+77-i,shift.length-1)]
   g3+=lanes[3][k]*c;g4+=lanes[4][k]*c;g5+=lanes[5][k]*c;g6+=lanes[6][k]*c
  }
  while(spans.length && spans[0].end<=t-duration)spans.shift()
  for(let n=spans.length-1;n>=0;n--){
   const seg=spans[n],lo=t-seg.end,hi=Math.min(duration,t-seg.begin)
   const first=(lo*(duration+1)+hi)*9
   if(seg.id===0){
    if(!w0)w0=segments[first]
    else for(let i=lo;i<hi;i++)w0+=kernel[i]
   }else if(seg.id===2){
    if(!w2)w2=segments[first]
    else for(let i=lo;i<hi;i++)w2+=kernel[i]
   }else if(!w1){
    w1=segments[first]
    for(let j=0;j<8;j++)ext[j]=segments[first+1+j]
   }else for(let i=lo;i<hi;i++){
    w1+=kernel[i]
    for(let j=0;j<8;j++)ext[j]+=waves[j][i]
   }
  }
  if(age>=0&&age<scenes[id][3]*4-duration){
   const last=spans[spans.length-1]
   if(last && last.end===t && last.id===id)last.end++
   else spans.push({id,begin:t,end:t+1})
  }
  weight[0]=w0;weight[1]=w1;weight[2]=w2
  gains[3]=g3;gains[4]=g4;gains[5]=g5;gains[6]=g6
  for(let j=3;j<7;j++)lanes[j][pos]=target[j]
  const clock=[0,0,0,clamp(f-delay,cache[3].length-1),clamp(f-31,cache[4].length-1),clamp(f-57,cache[5].length-1),clamp(f-13,cache[6].length-1)]
  const p0=apex[0].p,p1=apex[1].p,p2=apex[2].p,p3=cache[3][clock[3]].p,
        p4=cache[4][clock[4]].p,p5=cache[5][clock[5]].p,p6=cache[6][clock[6]].p
  // Static property loads keep the hot blend loop monomorphic.
  function xyz(v,l0,l1,l2,l3,l4,l5,l6){
   let x=v[0],y=v[1],z=v[2]
   if(w0!==0){x+=(l0[0]-v[0])*w0;y+=(l0[1]-v[1])*w0;z+=(l0[2]-v[2])*w0}
   if(w1!==0){x+=(l1[0]-v[0])*w1;y+=(l1[1]-v[1])*w1;z+=(l1[2]-v[2])*w1}
   if(w2!==0){x+=(l2[0]-v[0])*w2;y+=(l2[1]-v[1])*w2;z+=(l2[2]-v[2])*w2}
   if(g3!==0){x+=(l3[0]-v[0])*g3;y+=(l3[1]-v[1])*g3;z+=(l3[2]-v[2])*g3}
   if(g4!==0){x+=(l4[0]-v[0])*g4;y+=(l4[1]-v[1])*g4;z+=(l4[2]-v[2])*g4}
   if(g5!==0){x+=(l5[0]-v[0])*g5;y+=(l5[1]-v[1])*g5;z+=(l5[2]-v[2])*g5}
   if(g6!==0){x+=(l6[0]-v[0])*g6;y+=(l6[1]-v[1])*g6;z+=(l6[2]-v[2])*g6}
   return [x,y,z]
  }
  const p={
   belt:xyz(idle.belt,p0.belt,p1.belt,p2.belt,p3.belt,p4.belt,p5.belt,p6.belt),
   Rk:xyz(idle.Rk,p0.Rk,p1.Rk,p2.Rk,p3.Rk,p4.Rk,p5.Rk,p6.Rk),
   Ra:xyz(idle.Ra,p0.Ra,p1.Ra,p2.Ra,p3.Ra,p4.Ra,p5.Ra,p6.Ra),
   Rs:xyz(idle.Rs,p0.Rs,p1.Rs,p2.Rs,p3.Rs,p4.Rs,p5.Rs,p6.Rs),
   Re:xyz(idle.Re,p0.Re,p1.Re,p2.Re,p3.Re,p4.Re,p5.Re,p6.Re),
   Rw:xyz(idle.Rw,p0.Rw,p1.Rw,p2.Rw,p3.Rw,p4.Rw,p5.Rw,p6.Rw),
   Rh:xyz(idle.Rh,p0.Rh,p1.Rh,p2.Rh,p3.Rh,p4.Rh,p5.Rh,p6.Rh),
   Lk:xyz(idle.Lk,p0.Lk,p1.Lk,p2.Lk,p3.Lk,p4.Lk,p5.Lk,p6.Lk),
   La:xyz(idle.La,p0.La,p1.La,p2.La,p3.La,p4.La,p5.La,p6.La),
   Ls:xyz(idle.Ls,p0.Ls,p1.Ls,p2.Ls,p3.Ls,p4.Ls,p5.Ls,p6.Ls),
   Le:xyz(idle.Le,p0.Le,p1.Le,p2.Le,p3.Le,p4.Le,p5.Le,p6.Le),
   Lw:xyz(idle.Lw,p0.Lw,p1.Lw,p2.Lw,p3.Lw,p4.Lw,p5.Lw,p6.Lw),
   Lh:xyz(idle.Lh,p0.Lh,p1.Lh,p2.Lh,p3.Lh,p4.Lh,p5.Lh,p6.Lh),
   head:xyz(idle.head,p0.head,p1.head,p2.head,p3.head,p4.head,p5.head,p6.head),
   neck:xyz(idle.neck,p0.neck,p1.neck,p2.neck,p3.neck,p4.neck,p5.neck,p6.neck)
  }
  const [a,b,u]=weight
  const lead=4*u*(1-u)
  let [angle,r]=rest
  for(let j=0;j<3;j++){
   angle+=(apex[j].polar[0]-rest[0])*weight[j]
   r+=(apex[j].polar[1]-rest[1])*weight[j]
  }
   r-=3*lead; angle-=.27*lead*u+1.75*a*u*(.60-u)
  p.Rw[2]+=59*a*(1-a)
  const turn=7*a*(envelopes[4][clock[4]]*gains[4])**2
  p.head[2]+=5*lead+turn
  const [x,y]=p.Rw
  p.Rw[0]=p.Re[0]-r*Math.sin(angle)
  p.Rw[1]=p.Re[1]+r*Math.cos(angle)
  p.Rw[0]+=.78*(x-p.Rw[0]);p.Rw[1]+=.78*(y-p.Rw[1])
  for(const side of ['R','L']){
   let sign=side==='R'?-1:1
   p[side+'w'][0]+=sign*(5+9*(1-u)**2)*lead
   p[side+'w'][2]+=(18-8*u)*lead+7*u
   p[side+'s'][0]+=sign*2*lead
   p[side+'e'][0]+=sign*8*lead
   p[side+'k'][0]+=sign*2.4*lead
  }
  p.head[1]-=4*lead
  // Rw is updated halfway through the traversal. Keep the two offsets distinct.
  const wShift=.45*((x=>x*x*x*(10-15*x+6*x*x))(clamp(Math.min(t,600-f+delay)/120,1)))*(transfer-gains[3]*shift[clock[3]])
  const dzBody=23.2*u+1.35*lead-4.7+turn*.13/.75
  function translate(v,offset){v[0]+=offset;v[2]-=dzBody}
  const before=wShift+(x-p.Rw[0]-(5+9*(1-u)**2)*lead)*1.15/75
  translate(p.belt,before);translate(p.Rs,before);translate(p.Re,before);translate(p.Rw,before)
  const after=wShift+(x-p.Rw[0]-(5+9*(1-u)**2)*lead)*1.15/75
  translate(p.Rh,after);translate(p.Ls,after);translate(p.Le,after);translate(p.Lw,after)
  translate(p.Lh,after);translate(p.head,after)
  // A sustained explanation launches finite depth curves. Each
  // curve ends before the command can leave the history window.
  const dz=reach[pos]
  reach[pos]=0
  if(id===1){
   // The preceding arm is irrelevant after 154 ticks. Lateral phase
   // and the current command alone determine the hold and return.
   const phase=when-delay
   if(!age && !when)schedule('initial',Math.max(0,1-Math.abs(delay)/48))
   if(age===16){
    const h=Math.min(12,Math.max(-3,phase/50)),i=Math.floor(h)
    schedule('offset'+i,(1-h+i))
    schedule('offset'+(i+1),(h-i))
    const clip=x=>Math.min(1,Math.max(0,x))
    schedule('center',clip((phase-100)/35)*clip((320-phase)/35))
   }
   if(age===0 && when===0)inject(entry,gain)
   if(age===105 || age===255){
    const ramp=x=>Math.min(1,Math.max(0,x))
    if(age===105)inject(settle,Math.max(ramp((phase-100)/35),ramp(when/40)*ramp((phase-10)/30))*ramp((320-phase)/35))
    else inject(lower,ramp((phase-120)/40)*ramp((320-phase)/35))
   }
  }
  const trigger=id===1 ? steps.indexOf(age) : -1
  if(trigger>=0){
   const curve=pulse[trigger]
   for(let h=1;h<duration;h++)reach[(pos+h)%duration]+=curve[h-1]
  }
  if(a>0||b>0||u>0||dz)steer(p,a,b,u,ext,dz)
  // Offset the change in the first moment at the shoulders.
  const z=wrist[pos],c=counter[pos]
  if(z||c){
   wrist[pos]=counter[pos]=0
   p.Rw[2]+=z;p.head[2]+=c
   const shift=(1.15*z+13*c)/17.7
   p.Rs[2]-=shift;p.Ls[2]-=shift
  }
  const mix={p,explain:b,hand:a*apex[0].hand+b*apex[1].hand,bend:u}
  return output(combine(first,t++,clock,true,false,gains,120|(1<<first),mix,view))
 }
 return {next,start}
}
function playback(m,d,events,g=[],view=null){
 const e=normalize(events),q=stream(m,d,view),start=q.start,last=e.at(-1)||[0,m]
 const end=Math.ceil((start+Math.max(720,d+600,last[0]+4*scenes[last[1]][3],...g.map(x=>x[0]+duration)))/4)*4
 let j=0;const frames=[]
 return {start,end,at(t){
  if(!Number.isInteger(t)||t<0||t>end)throw RangeError('tick')
  while(frames.length<=t){
   const f=frames.length-start
   frames.push(q.next(e[j]?.[0]===f?e[j++][1]:null,g.filter(x=>x[0]===f).map(x=>x.slice(1))))
  }
  return frames[t]
 }}
}
module.exports={playback,stream,pairs,parts,normalize}

function single(i,t,view=null){
 if(!Number.isInteger(t)||t<0||t>4*scenes[i][3])throw RangeError('tick')
 if(!cache[i][t])cache[i][t]=space(i,t/4)
 const c=Array(7).fill(0);c[i]=t
 return output(combine(i,t,c,true,false,ones,1<<i,null,view))
}
module.exports.single=single
function output(q){
 q.p.Rw=q.right.wrist
 q.p.Re=q.right.elbow
 return q
}
