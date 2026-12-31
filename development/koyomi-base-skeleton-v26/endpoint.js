const m=require('./skeleton.json'),assert=require('node:assert/strict')
const a=require(process.argv[2]||'../koyomi-base-skeleton-v25/live.js')(m),b=require('./live.js')(m)
for(const s of [a,b]){
 for(const [k,v] of Object.entries(m.steps['着座']))s.set(k,v)
 for(let i=0;i<s.sitTicks;i++){s.tick();assert(!s.warning)}
 assert.equal(s.current.progress,1)
}
assert.deepEqual(a.target,b.target)
const rows=['joint,axis,target,v25,v26,error25,error26']
let before=0,after=0
b.axes.forEach(({k,label},i)=>{
 const t=b.target[i],x=a.current.q[i],y=b.current.q[i],u=Math.abs(t-x),v=Math.abs(t-y)
 assert(v<=u+1e-8)
 if(/^(Knee|Ankle|Hip)\./.test(k)&&i===b.offsets[k])assert(v<u)
 before+=u;after+=v
 rows.push([k,label,t,x,y,u,v].join(','))
})
console.log(before/b.axes.length,after/b.axes.length)
require('fs').writeFileSync('endpoint.csv',rows.join('\n')+'\n')
