const scenes=[
 ['あいさつ','greeting','ParamGreeting',110,48,62,'07'],
 ['説明','explain','ParamExplain',114,50,64,'08'],
 ['お礼','thanks','ParamBow',134,60,74,'09'],
 ['左右の重心移動','balance','ParamWeightShift',150],
 ['顔の左右往復','turn','ParamAngleX',172],
 ['口の開閉','mouth','ParamMouthOpenY',150,68,81,'14'],
 ['呼吸','breath','ParamBreath',120,54,54,'inhale']]
const names={N:'neck',O:'head',C:'belt',S:'Rs',s:'Ls',E:'Re',e:'Le',W:'Rw',w:'Lw',H:'Rh',h:'Lh',K:'Rk',k:'Lk',A:'Ra',a:'La'}
function control(i,f){
 const [, , ,end,a,b]=scenes[i]
 const ramp=(l,r)=>{let u=Math.max(0,Math.min(1,(f-l)/(r-l)));return u**3*(10-15*u+6*u*u)}
 if(i===3)return weight(f/30)
 if(i===4)return -ramp(0,42)+2*ramp(56,116)-ramp(130,172)
 if(i===5)return ramp(37,68)-ramp(81,111)
 if(i===6)return (1-Math.cos(Math.PI*(f<=54?f/54:(120-f)/66)))/2
 return ramp(0,a)-ramp(b,end)
}
function sample(i,j,f){
 f=Math.max(0,Math.min(scenes[i][3],f))
 if(i===3)return pose(anchors,j,f/30)
 const u=control(i,f),b=anchors['neutral'+j],p=structuredClone(b)
 if(!u||i===5)return p
 const start=art['exhale'+j].points,end=art[(i===4?(u<0?'12':'13'):scenes[i][6])+j].points
 const mix=(x,y)=>x+(y-x)*Math.abs(u)
 if(i===4){
  // Centre the head on the neck rather than following crop offsets.
  p.head[0]+=u*2.6*Math.cos(j*Math.PI/4)
  return p
 }
 if(i===6){
  for(let k of ['Rs','Ls','neck','head','Re','Le']){
   const lift=k==='head'?.55:k.endsWith('e')?.75:1.8
   p[k][1]-=lift*u
  }
  return p
 }
 for(let [n,key] of Object.entries(names)){
  if('AaKk'.includes(n)||i!==2&&'CHh'.includes(n))continue
  p[key]=b[key].map((x,d)=>{
   const offset=(start.A[d]+start.a[d]-end.A[d]-end.a[d])/2
   return mix(x,end[n][d]+offset)
  })
 }
 if(i<2){
  let polar=(x,y)=>[Math.atan2(x[1]-y[1],x[0]-y[0]),Math.hypot(x[0]-y[0],x[1]-y[1])]
  let [a,r]=polar(b.Rw,b.Re),[z,l]=polar(end.W,end.E)
  let theta=Math.atan2(Math.sin(z-a),Math.cos(z-a)),dir=j>=3&&j<=6?-1:1
  if(!i&&Math.abs(theta)>2.45&&dir*theta<0)theta+=dir*2*Math.PI
  p.Rw=p.Re.map((v,d)=>v+mix(r,l)*(d?Math.sin:Math.cos)(a+theta*u))
 }
 if(i===2){
  const rear=4*u*Math.sin(j*Math.PI/4)
  for(let k of ["belt","Rh","Lh"])p[k][0]+=rear
  for(let k of ["Rk","Lk"])p[k][0]+=.35*rear
 }
 // Settle incidental lateral sway while retaining arm dynamics and forward lean.
 if(j===0||j===4){
  const dx=(cx(b)-cx(p))*(i===2?.9:.68)/.38
  for(let k of ['head','neck','Rs','Ls','Re','Le','Rw','Lw'])p[k][0]+=dx
 }
 return p
}
if(typeof module!=='undefined')module.exports={scenes,names,sample,control}
