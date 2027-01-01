// x toward character left, y down, z forward. All lengths in artwork pixels.
const add3=(a,x,y,z)=>[a[0]+x,a[1]+y,a[2]+z]
const blend3=(a,b,t=.5)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t]
const norm3=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2])
function space(i,f,fix=true){
 const v=Array.from({length:8},(_,j)=>sample(i,j,f)),p={},u=control(i,f)
 for(const [k,xy] of Object.entries(v[0])){
  if(k.endsWith('foot'))continue
  let depth=0
  for(let j=0;j<8;j++)depth-=Math.sin(j*Math.PI/4)*(v[j][k][0]-(v[j].Ra[0]+v[j].La[0])/2)/4
  p[k]=[xy[0]-180.22,xy[1],depth]
 }

 // Offsets in depth only, leaving the projected mass centres unchanged.
 if(fix){
  if(i===0)p.Rw[2]+=31*u*u
  if(i===2)for(let n of ['R','L']){
   const lead=4*u*(1-u)
   p[n+'w'][2]+=24*lead
   p[n+'e'][2]+=12*lead
  }
  // Counter the added arm moment through the trunk and hips. Moving mass fraction is 0.75.
  const dz=i===0?.0115*31*u*u:i===2?2*(.0115*24+.025*12)*4*u*(1-u):0
  for(const k of Object.keys(p))if(!/[ka]$/.test(k))p[k][2]-=dz/.75
 }
 const hip=blend3(p.Rh,p.Lh),s=blend3(p.Rs,p.Ls)
 const shapes=[],seams=new Set()
 function part(id,a,b,r,links=''){
  shapes.push({id,a,b,r})
  for(let k of links.split(' ').filter(Boolean))seams.add([k,id].sort().join(':'))
 }
 part('skull',add3(p.head,0,-6,0),add3(p.head,0,6,0),35)
 // Front facial envelope rotates with yaw and bends down when bowing.
 const yaw=i===4?u*Math.PI/4:0,pitch=i===2?u*.67:0
 function facial(y,z){
  const forward=z*Math.cos(pitch)-y*Math.sin(pitch)
  return add3(p.head,forward*Math.sin(yaw),y*Math.cos(pitch)+z*Math.sin(pitch),forward*Math.cos(yaw))
 }
 part('nose',facial(5,30),facial(8,36),3,'skull')
 part('jaw',facial(20,25),facial(24+(i===5?u*4:0),22),10,'skull')
 part('neck',p.head,s,11,'skull')
 part('chest',fix?blend3(s,hip,.145):s,blend3(s,hip,.41),29+(i===6?u:0),'neck')
 part('shoulders',p.Rs,p.Ls,13,'chest neck')
 part('waist',blend3(s,hip,.41),hip,25,'chest')
 part('pelvis',blend3(p.Rh,p.Lh,.28),blend3(p.Rh,p.Lh,.72),24,'waist')
 for(let n of ['R','L']){
  let sign=n==='R'?-1:1
  let a=p[n+'a'],k=p[n+'k'],h=blend3(p[n+'h'],hip,.47),shoulder=p[n+'s'],e=p[n+'e'],w=p[n+'w']
  if(fix)h[0]+=sign*1.65
  const aboveKnee=blend3(h,k,.69)
  part(n+'thigh',h,aboveKnee,20,'pelvis waist')
  part(n+'knee',aboveKnee,k,fix?15:20,n+'thigh')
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
  part(n+'thumb',hand(-sign*7,fix?13:10),hand(-sign*13,24),2.8,n+'palm')
 }
 return {shapes,seams,p}
}
function gap(A,B){
 const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],sat=x=>Math.max(0,Math.min(1,x))
 const u=sub(A.b,A.a),v=sub(B.b,B.a),w=sub(A.a,B.a)
 const a=dot(u,u),b=dot(u,v),c=dot(v,v),d=dot(u,w),e=dot(v,w),D=a*c-b*b
 let s=D>1e-10?sat((b*e-c*d)/D):0,t=c?(b*s+e)/c:0
 if(t<0||!c){t=0;s=a?sat(-d/a):0}
 else if(t>1){t=1;s=a?sat((b-d)/a):0}
 let x=w[0]+s*u[0]-t*v[0],y=w[1]+s*u[1]-t*v[1],z=w[2]+s*u[2]-t*v[2]
 return Math.sqrt(x*x+y*y+z*z)-A.r-B.r
}
if(typeof module!=='undefined')module.exports={space,gap,norm3,blend3}
