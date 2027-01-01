const fs=require('fs'),{synchronous}=require('./runtime34.cjs')
fs.mkdirSync('sync18',{recursive:true})
for(let i=1;i<128;i++)if([0,1,2,4].includes(i&7)){
 const samples=Array.from({length:689},(_,k)=>synchronous(i,k).shapes.flatMap(q=>[...q.a,...q.b,q.r]))
 fs.writeFileSync('sync18/'+i+'.json',JSON.stringify(samples))
}
