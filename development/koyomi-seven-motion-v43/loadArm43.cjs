const {stream}=require('./runtime43.cjs')
const cases=require('./cases38.cjs')
let n=0
for(;;){
 const [m,d,e,g]=cases[(n/600+Number(process.argv[2]))%cases.length]
 const q=stream(m,d)
 for(let i=0;i<600;i++){
  const f=i-q.start
  const pose=q.next(e.find(x=>x[0]===f)?.[1]??null,g.filter(x=>x[0]===f).map(x=>x.slice(1)))
  if(!Number.isFinite(pose.p.Rw[0]))throw Error('pose')
 }
 n+=600
 console.log(n)
}
