const old=[...require('./cases34.cjs'),...require('./cases36.cjs')]
const seen=new Set(old.map(x=>JSON.stringify(x.slice(0,3))))
let cases=[]
for(const seed of [460213,710937]){
 let n=seed
 function rnd(x){n=(Math.imul(1664525,n)+1013904223)>>>0;return Math.floor(n*x/4294967296)}
 for(let i=0;i<24;i++){
  const m=i%3,d=rnd(361)-180
  let t=rnd(415),id=m
  const e=Array.from({length:[1,2,6,12,3,4,7,5][i%8]},(_,j)=>[t+=j?i%8===1?152+rnd(5):1+rnd(i%8===3?4:i%8===2?22:110):0,id=(id+1+rnd(2))%3])
  const g=i%4===3?[[28,3,.42],[130,3,1],[143,6,.2],[170,4,.4],[220,5,.55],[311,6,1]]:[]
  const key=JSON.stringify([m,d,e])
  if(seen.has(key))throw Error(key)
  seen.add(key);cases.push([m,d,e,g])
 }
}
module.exports=cases
