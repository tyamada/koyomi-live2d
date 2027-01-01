const {clock}=require('./clock39.cjs'),{stream}=require('./runtime39.cjs')
const assert=require('node:assert/strict')
console.log('case,ticks,arm_inputs,channels,max_batch,retries')
for(const [i,[m,d,e,g]] of require('./cases38.cjs').entries()){
 const a=clock(m,d),b=stream(m,d),end=a.start+Math.max(e.at(-1)[0],g.at(-1)?.[0]??0)+160
 let j=0,k=0,n=0,max=0,retries=0
 for(let t=0;t<=end;t++){
  const f=t-a.start,ms=t/.12
  if(e[j]?.[0]===f)assert.equal(a.submit(ms,e[j++][1]),t)
  while(g[k]?.[0]===f)assert.equal(a.submit(ms,null,[g[k++].slice(1)]),t)
  if(t<end&&(t%71<4||t%193<10))continue
  do{
   let before=n
   const more=a.drain(ms,(idx,p)=>{
    assert.equal(n++,idx)
    const h=idx-a.start
    const expected=b.next(e.find(x=>x[0]===h)?.[1]??null,g.filter(x=>x[0]===h).map(x=>x.slice(1)))
    assert.deepEqual(p,expected)
   })
   max=Math.max(max,n-before)
   if(!more)break
   retries++
  }while(true)
 }
 assert(n===end+1&&j===e.length&&k===g.length&&max<=8)
 console.log([i,n,j,k,max,retries].join())
}
