const seen=new Set(require('./cases34.cjs').map(x=>JSON.stringify(x.slice(0,3))))
const out=[]
for(let seed of [93757,908143]){
 let n=seed
 const rnd=x=>(n=(Math.imul(n,1664525)+1013904223)>>>0)%x
 for(let i=0;i<32;i++){
  const m=i%3,d=rnd(381)-190
  let t=20+rnd(383),id=m
  const count=[1,2,4,7,2,12,5,3][i%8]
  const e=Array.from({length:count},(_,j)=>[t+=!j?0:i%8===4?152+rnd(5):1+rnd(i%8===5?4:i%8===3?38:126),id=(id+1+rnd(2))%3])
  const g=i%8===7?[[47,3,0],[112,3,1],[134,6,0],[222,6,1]]:[]
  const key=JSON.stringify([m,d,e])
  if(seen.has(key))throw Error(key)
  seen.add(key);out.push([m,d,e,g])
 }
}
module.exports=out
