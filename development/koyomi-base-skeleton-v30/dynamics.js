const m=require('./skeleton.json'),s=require('./live.js')(m)
const inspect=require('./forces.js')(m)
function sample(s,t){
 let q=s.stance('着座',t),f=s.fk(q),g=s.contact(f,'着座',true)
 return {t,q,g,p:Object.fromEntries(Object.keys(f.p).map(k=>[k,f.p[k].map((v,i)=>v+g.off[i])]))}
}
function stats(r){
 let low=k=>Math.min(...r.map(x=>x[k])),high=k=>Math.max(...r.map(x=>x[k]))
 return [low('margin'),low('cop'),high('cop'),high('mu'),low('n'),high('n'),low('static'),r.filter(x=>x.margin<0).length].map(x=>+x.toFixed(4))
}
module.exports={s,m,sample,inspect,stats}
// Inverse dynamics of the same 20 point masses as center(). The moment
// terms include the individual accelerations, not just COM translation.
// The seat bears vertical load only. All tangential force is at the floor.
const fs=require('fs'),assert=require('assert/strict'),N=s.sitTicks
function series(k,n){return Array.from({length:n+1},(_,i)=>sample(k,i/n))}
function save(name,a){const keys=Object.keys(a[0]);fs.writeFileSync(name+'.csv',[keys,...a.map(r=>keys.map(k=>r[k]))].map(r=>r.join(',')).join('\n')+'\n')}
function drift(a){
 let far=0,pad=0,y=0,z=0
 for(let f of a){
 for(let k of ['Heel.L','Heel.R']){
 far=Math.max(far,Math.abs(f.p[k][0]-a[0].p[k][0]))
 y=Math.max(y,Math.abs(f.p[k][1]))
 z=Math.max(z,Math.abs(f.p[k][2]-a[0].p[k][2]))
 }
 f.g.pads.forEach((v,i)=>pad=Math.max(pad,Math.hypot(...v.map((x,j)=>x-a[0].g.pads[i][j]))))
 }
 return {far,y,z,pad}
}
function check(r,friction=.20){
 for(let v of r)assert(v.margin>0&&v.mu<friction&&v.static>0&&v.n>0&&Math.abs(v.x)<.01,JSON.stringify(v))
}
function cycle(a){return [...a,...Array(30).fill(a.at(-1)),...a.slice(0,-1).reverse()]}
const current=series(s,N),reference=series(require(process.argv[2]||'../koyomi-base-skeleton-v29/live.js')(m),228)
const ref=drift(reference),dense=series(s,N*8),now=drift(dense)
assert(ref.far<1e-7&&now.pad<1e-7&&now.far<1e-7)
const landing=current[N/2].p.Pelvis,excursion=[0,0,0]
for(let a of dense){
 assert(a.q.every((x,k)=>x>=s.axes[k].min-1e-7&&x<=s.axes[k].max+1e-7))
 assert(a.q.rock>=-9.0000001&&a.q.rock<=1e-7)
 // The post-contact extension moves the pelvis slightly along the seat.
 if(a.t>=0.5){
  assert(a.g.seat)
  a.p.Pelvis.forEach((v,i)=>excursion[i]=Math.max(excursion[i],Math.abs(v-landing[i])))
  assert(excursion[0]<1e-7&&excursion[1]<.025&&excursion[2]<.835)
 }
}
const baseline=stats(inspect(series(s,111))),normal=inspect(cycle(current))
check(normal);check(inspect(cycle(dense),480))
const overspeed=[]
for(const factor of [1,2,4,8,16]){
 const rows=inspect(series(s,111*factor),60*factor)
 check(rows)
 const a=stats(rows)
 overspeed.push({factor,minMargin:a[0],maxMu:a[3],minNormal:a[4],outside:a[7]})
 if(factor===1)save("overspeed",rows)
}
save("overspeed-density",overspeed)
save('dynamics',normal)
const stress=[]
for(let h of [1.45,1.6,1.75])for(let share of [.45,.55,.65])for(let hz of [30,60,72,90]){
 const r=inspect(cycle(current),hz,h,share),a=stats(r)
 check(r);check(inspect(cycle(dense),hz*8,h,share))
 stress.push({h,share,hz,margin:a[0],mu:a[3],minNormal:a[4],maxNormal:a[5],outside:a[7],slipAt020:r.filter(x=>x.mu>.2).length})
}
save('stress',stress)
const cache=new Map()
function at(t){if(!cache.has(t))cache.set(t,sample(s,t));return cache.get(t)}
let tests=[]
for(let d of [1,-1])for(let cut=1;cut<N;cut++){
 let t=d===1?0:1,v=0,stop=0,rows=[at(t)]
 for(let i=0;i<cut+2*N;i++){
 ;[t,v]=s.seatPhase(t,i<cut?d:-d,v)
 if(i>=cut&&!stop&&(v===0||t===0||t===1))stop=i-cut+1;rows.push(at(t))
 if(i>=cut&&t===(d===1?0:1))break
 }
 assert(t===(d===1?0:1))
 const r=inspect(rows,60,1.75);check(r)
 assert(stop>0&&stop<=34);const a=stats(r);tests.push({direction:d,cut,margin:a[0],mu:a[3],minNormal:a[4],maxNormal:a[5],stop})
}
save('reversal',tests)
const report={ref,now,excursion,baseline,normal:stats(normal),dense:stats(inspect(cycle(dense),480)),reversals:tests.length,minMargin:Math.min(...tests.map(v=>v.margin)),maxMu:Math.max(...tests.map(v=>v.mu))}
console.log(report)
fs.writeFileSync('physical.json',JSON.stringify(report,null,2)+'\n')
