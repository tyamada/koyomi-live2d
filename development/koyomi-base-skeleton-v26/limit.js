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
const a=state(84.5734,101.7334)
let l=84.5734,h=90
for(let i=0;i<40;i++){
 const m=(l+h)/2
 if(state(m,94).height>a.height)l=m
 else h=m
}
console.log(a,state(a.hip,94),state(h,94))
