const fs=require('fs'),assert=require('assert/strict')
Object.assign(global,require('./timing.js'),{anchors:require('./anchors.js'),art:require('./landmarks.js')},require('./move.js'))
const {space,gap,norm3,blend3}=require('./solid.js')
const add3=(a,x,y,z)=>[a[0]+x,a[1]+y,a[2]+z]
const cache=scenes.map((s,i)=>Array.from({length:s[3]*4+1},(_,k)=>space(i,k/4)))
const idle=cache[0][0].p
function combine(mask,k,fix){
 const i=[0,1,2].find(j=>mask&(1<<j))??7
 const get=j=>cache[j][Math.min(k,cache[j].length-1)].p
 const value=j=>mask&(1<<j)?control(j,Math.min(k/4,scenes[j][3])):0
 const u=value(i)
 let p={}
 for(const key in idle){
  p[key]=idle[key].map((v,d)=>{
   let n=v
   for(let j=0;j<7;j++)if(mask&(1<<j))n+=get(j)[key][d]-v
   return n
  })
 }
 // Symmetric offsets cancel in the original mass model.
 if(fix && (mask&12)===12){
  const bump=(centre,width)=>{
   const d=(k-centre)/width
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
 part('chest',true?blend3(s,hip,.145):s,blend3(s,hip,.41),29+(value(6)),'neck')
 part('shoulders',p.Rs,p.Ls,13,'chest neck')
 part('waist',blend3(s,hip,.41),hip,25,'chest')
 part('pelvis',blend3(p.Rh,p.Lh,.28),blend3(p.Rh,p.Lh,.72),24,'waist')
 for(let n of ['R','L']){
  let sign=n==='R'?-1:1
  let a=p[n+'a'],k=p[n+'k'],h=blend3(p[n+'h'],hip,.47),shoulder=p[n+'s'],e=p[n+'e'],w=p[n+'w']
  h[0]+=sign*1.65
  const aboveKnee=blend3(h,k,.69)
  part(n+'thigh',h,aboveKnee,20,'pelvis waist')
  part(n+'knee',aboveKnee,k,true?15:20,n+'thigh')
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
  part(n+'thumb',hand(-sign*7,true?13:10),hand(-sign*13,24),2.8,n+'palm')
 }
 return {shapes,seams,p}
}
const masks=Array.from({length:128},(_,i)=>i).filter(m=>m&&[0,1,2,4].includes(m&7))
const seams=cache[0][0].seams,parts=cache[0][0].shapes.map(x=>x.id)
const pairs=parts.flatMap((a,i)=>parts.slice(0,i).flatMap((b,j)=>seams.has([a,b].sort().join(':'))?[]:[[i,j]]))
const rows=['mask,min_gap,pair,tick,bad_ticks,min_left,max_left,margin,min_vertical,max_friction']
for(const mask of masks){
 let min=Infinity,pair,tick,bad=0,L=1,H=0,M=100,Y=1,F=0
 const X=[],Z=[],samples=[],loads=[]
 for(let k=0;k<=688;k++){
  const {p,shapes}=combine(mask,k,process.argv[2]==='fix')
  let low=Infinity
  for(const [i,j] of pairs){
   const d=gap(shapes[i],shapes[j])
   if(d<min){min=d;pair=parts[i]+'-'+parts[j];tick=k}
   low=Math.min(low,d)
  }
  bad+=+(low<=0)
  X.push({...p,Rfoot:[139-180.22,169-180.22,532],Lfoot:[192-180.22,221-180.22,532]})
  Z.push({...Object.fromEntries(Object.entries(p).map(([id,[x,y,z]])=>[id,[z,y]])),Rfoot:[-3,38,532],Lfoot:[-3,38,532]})
  if(process.argv[2]==='fix')samples.push(shapes.flatMap(q=>[...q.a,...q.b,q.r]))
 }
 for(let k=0;k<=688;k++){
  const [x,z]=[X,Z].map(arr=>force(t=>arr[Math.min(688,Math.max(0,Math.round(t*120)))],k/120))
  L=Math.min(L,x.left);H=Math.max(H,x.left);M=Math.min(M,z.cop+3,38-z.cop);Y=Math.min(Y,z.vertical);F=Math.max(F,Math.hypot(x.friction,z.friction))
  loads.push([x.left,x.com,z.com,x.cop,z.cop])
 }
 if(samples.length)fs.writeFileSync('cache/'+mask+'.json',JSON.stringify({samples,loads}))
 rows.push([mask,min,pair,tick,bad,L,H,M,Y,F].join())
}
fs.writeFileSync(process.argv[2]+'.csv',rows.join('\n')+'\n')
