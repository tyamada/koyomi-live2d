const {stream}=require('./runtime48.cjs')
const cases=require('./cases38.cjs')
// Resolve the event lists once. The stream still computes each pose.
const inputs=cases.map(([m,d,e,g])=>{
 const arms=new Map(e),updates=new Map()
 for(const [tick,i,v] of g){
  if(!updates.has(tick))updates.set(tick,[])
  updates.get(tick).push([i,v])
 }
 return {m,d,arms,updates}
})
let n=0
for(;;){
 const {m,d,arms,updates}=inputs[(n/600+Number(process.argv[2]))%cases.length]
 const q=stream(m,d)
 for(let i=0;i<600;i++){
  const f=i-q.start
  const pose=q.next(arms.get(f)??null,updates.get(f))
  if(!Number.isFinite(pose.p.Rw[0]))throw Error('pose')
 }
 n+=600
 console.log(n)
}
