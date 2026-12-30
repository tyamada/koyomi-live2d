// Static diagnostic only. Keep heel contact and horizontal soles.
const s=require('./live.js')(require('./skeleton.json'))
function state(hip,knee){
 const q=s.stance('着座',1)
 for(const side of ['.L','.R']){
  q[s.offsets['Hip'+side]]=hip
  q[s.offsets['Knee'+side]]=knee
  q[s.offsets['Ankle'+side]]=hip+9-knee
 }
 const f=s.fk(q),g=s.contact(f,'着座',true)
 const pos=f.p.Pelvis.map((v,i)=>v+g.off[i])
 return {hip,knee,ankle:hip+9-knee,height:pos[1],depth:pos[2],seat:g.seat}
}
const a=state(84.63975,101.54975)
let l=84.63975,h=90
for(let i=0;i<40;i++){
 const m=(l+h)/2
 if(state(m,94).height>a.height)l=m
 else h=m
}
console.log(a,state(a.hip,94),state(h,94))
// Keep the same trunk motion. Approach the alternative endpoint by seat contact.
const inspect=require('./forces.js')(require('./skeleton.json'))
function trial(hip,knee){
 const rows=[]
 for(let i=0;i<=228;i++){
  const t=i/228,q=s.stance('着座',t),x=Math.min(1,2*t)
  const blend=x**3*(10-15*x+6*x*x)
  for(const side of ['.L','.R']){
   q[s.offsets['Hip'+side]]+=(hip-a.hip)*blend
   q[s.offsets['Knee'+side]]+=(knee-a.knee)*blend
   q[s.offsets['Ankle'+side]]+=((hip-a.hip)-(knee-a.knee))*blend
  }
  const f=s.fk(q),g=s.contact(f,'着座',true)
  const p=Object.fromEntries(Object.entries(f.p).map(([key,v])=>[key,v.map((u,j)=>u+g.off[j])]))
  rows.push({t,p,g})
 }
 const r=inspect([...rows,...Array(30).fill(rows.at(-1)),...rows.slice(0,-1).reverse()])
 const worst=r.reduce((a,b)=>a.margin<b.margin?a:b)
 return {hip,knee,minMargin:worst.margin,worstTick:worst.i,outside:r.filter(x=>x.margin<0).length,maxMu:Math.max(...r.map(x=>x.mu))}
}
const check={adopted:trial(a.hip,a.knee),fixedHip:state(a.hip,94),fixedHeight:state(h,94),fixedHeightTrial:trial(h,94)}
console.log(check)
require('fs').writeFileSync('knee-trials.json',JSON.stringify(check,null,2)+'\n')
