// +1 = the character's left; it is screen-right in front view.
function weight(t){
 const ease=x=>x<=0?0:x>=1?1:x*x*x*(10+x*(6*x-15))
 return ease((t-.15)/1.15)-2*ease((t-1.60)/1.72)+ease((t-3.55)/1.2)
}
function smooth(src,j,t){
 const b=src['neutral'+j],l=src['left'+j],r=src['right'+j],z=weight(t),u=Math.abs(z)
 const p={}
 for(const name of Object.keys(b)){
  if(/^[RL](foot|a)$/.test(name)){p[name]=b[name].slice();continue}
  p[name]=b[name].map((v,d)=>{
   let a=v-r[name][d],h=l[name][d]-v
   // C2 monotone transition through neutral, even for asymmetric reference poses.
   const slope=a*h>0?2*a*h/(a+h):0,goal=z>=0?h:a
   if(u===1)return (z>=0?l:r)[name][d]
   return v+z*(slope+(goal-slope)*(Math.sqrt(.16+u*u)-.4)/(Math.sqrt(1.16)-.4))
  })
 }
 return p
}
// Lumped masses in percent, uniform link centres. y points down.
function masses(p,upper=1){
 let parts=[]
 function link(m,a,b=a){parts.push([m,(a[0]+b[0])/2,(a[1]+b[1])/2])}
 link(13*upper,p.head)
 for(let s of ['L','R']){
  link(15*upper,p[s+'s'],p[s+'h'])
  link(6,p[s+'h'],p.belt)
  link(2.7*upper,p[s+'s'],p[s+'e'])
  link(2.3*upper,p[s+'e'],p[s+'w'])
  link(10,p[s+'h'],p[s+'k'])
  link(5.5,p[s+'k'],p[s+'a'])
  let [l,r,y]=p[s+'foot']
  link(2,p[s+'a'],[(l+r)/2,y])
 }
 return parts
}
function cx(p){
 const a=masses(p)
 return a.reduce((s,[m,x])=>s+m*x,0)/a.reduce((s,[m])=>s+m,0)
}
// Correct lateral displacement relative to the idle drawing. Profiles have no lateral projection.
function pose(src,j,t){
 const p=smooth(src,j,t),b=src['neutral'+j],z=weight(t)
 if(!z||j%4===2)return p
 const span=b.La[0]-b.Ra[0],base=cx(b)
 let shift=.10*span*z
 if(j%4===0)shift+=((b.La[0]+b.Ra[0])/2-base)*z*z
 const dx=(base+shift-cx(p))/.38
 for(const key of ['head','neck','Rs','Ls','Re','Le','Rw','Lw'])p[key][0]+=dx
 return p
}
// Estimate vertical reactions from moments about the floor, no saturation.
function force(at,t,h=1/120,upper=1,gravity=1){
 const p=at(t),a=masses(at(t-h),upper),b=masses(p,upper),c=masses(at(t+h),upper)
 const floor=p.Rfoot[2],g=gravity*9.81*(floor-at(0).head[1]+41)/1.60
 let mass=0,mx=0,torque=0,fy=0,fx=0
 b.forEach(([m,x,y],i)=>{
  const ax=(a[i][1]+c[i][1]-2*x)/(h*h),ay=(a[i][2]+c[i][2]-2*y)/(h*h)
  const load=m*(g-ay)
  torque+=load*x-m*ax*(floor-y);fy+=load;fx+=m*ax
  mx+=m*x;mass+=m
 })
 const cop=torque/fy,left=(cop-p.Ra[0])/(p.La[0]-p.Ra[0])
 return {com:mx/mass,cop,left,right:1-left,vertical:fy/(mass*g),friction:Math.abs(fx)/fy}
}
if(typeof module!=='undefined')module.exports={pose,raw,weight,force,cx}
function raw(src,j,t){
 const b=src['neutral'+j],l=src['left'+j],r=src['right'+j],z=weight(t),u=Math.abs(z)
 const p={}
 for(const name of Object.keys(b)){
  if(/^[RL](foot|a)$/.test(name)){p[name]=b[name].slice();continue}
  p[name]=b[name].map((v,d)=>{
   let a=v-r[name][d],h=l[name][d]-v
   // C2 monotone transition through neutral, even for asymmetric reference poses.
   const slope=a*h>0?2*a*h/(a+h):0,goal=z>=0?h:a
   if(u===1)return (z>=0?l:r)[name][d]
   return v+z*(slope+(goal-slope)*u*u*(6-8*u+3*u*u))
  })
 }
 return p
}
