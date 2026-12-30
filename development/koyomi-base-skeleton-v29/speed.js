// Independent unrounded check with matching time steps and equal-duration holds.
const m=require('./skeleton.json'),inspect=require('./forces.js')(m),assert=require('node:assert/strict')
const old=require(process.argv[2]||'../koyomi-base-skeleton-v28/live.js')(m),now=require('./live.js')(m)
function run(s,n,k) {
 const rows=Array.from({length:n*k+1},(_,i)=>{
  const t=i/(n*k),f=s.fk(s.stance('着座',t)),g=s.contact(f,'着座',true)
  const p=Object.fromEntries(Object.entries(f.p).map(([key,v])=>[key,v.map((x,j)=>x+g.off[j])]))
  return {p,g,t}
 })
 const a=inspect(n===111?rows:[...rows,...Array(30*k).fill(rows.at(-1)),...rows.slice(0,-1).reverse()],60*k)
 return [Math.min(...a.map(x=>x.margin)),Math.max(...a.map(x=>x.mu))]
}
let out=['ticks,factor,margin28,margin29,mu28,mu29']
for(let n of [111,228])for(let k of n===111?[1,2,4,8,16]:[1,8]){
 const [a,b]=run(old,n,k),[c,d]=run(now,n,k)
 assert(c>=a&&d<=b)
 out.push([n,k,a,c,b,d].join(','))
}
require('fs').writeFileSync('speed.csv',out.join('\n')+'\n')
