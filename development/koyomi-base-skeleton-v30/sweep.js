// Cross-check braking monotonicity, seat contact and load timing.
const s=require('./live.js')(require('./skeleton.json')),assert=require('assert/strict')
for(const d of [1,-1])for(let i=1;i<228;i++){
 let v=d*34,t=d===1?i/228:1-i/228,prev=1
 for(let j=1;j<=34;j++){
  let u=t
  ;[t,v]=s.seatPhase(t,-d,v)
  let rate=228*(t-u)*d
  assert(rate>=-1e-8&&rate<=prev+1e-8,JSON.stringify({d,i,j,prev,rate}))
  prev=rate
  if(!v||t===0||t===1)break
  assert(j<34)
 }
}
const a=require('fs').readFileSync('dynamics.csv','utf8').trim().split('\n').slice(1,230).map(x=>x.split(',').map(Number))
for(let i=1;i<a.length;i++){
 assert(a[i][7]>=a[i-1][7]&&(i>114||a[i][7]===0))
}
console.log('50%,90%',...[.5,.9].map(x=>a.findIndex(p=>p[7]>=.55*x)))
