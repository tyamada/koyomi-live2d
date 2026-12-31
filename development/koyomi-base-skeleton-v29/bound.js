// Necessary friction for the measured COM displacement and vertical reactions.
// Sum the sagittal second differences weighted by (57-i) before the seat bears load.
const s=require('./live.js')(require('./skeleton.json')),inspect=require('./forces.js')(require('./skeleton.json'))
const rows=Array.from({length:115},(_,i)=>{
 const t=i/228,f=s.fk(s.stance('着座',t)),g=s.contact(f,'着座',true)
 return {t,g,p:Object.fromEntries(Object.entries(f.p).map(([k,v])=>[k,v.map((a,j)=>a+g.off[j])]))}
})
const z=rows.map(x=>s.center(x.p)[2])
const forces=inspect(rows,60,1.75).slice(0,-1)
const scale=9.81*require('./skeleton.json').height/(1.75*60**2)
const travel=z[114]-z[0],last=z[114]-z[113]
const lower=Math.abs(travel-57*last)/forces.reduce((v,row,i)=>v+Math.abs(57-i)*row.n*scale,0)
const peak=Math.max(...forces.map(x=>x.mu))
require('node:assert/strict')(lower<=peak&&forces.every(x=>x.n>0&&x.load===0))
console.log({travel,last,lower,peak})
