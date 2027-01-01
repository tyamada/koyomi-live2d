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
 return {p}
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
