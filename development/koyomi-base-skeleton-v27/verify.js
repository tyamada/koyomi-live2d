const fs=require('fs'),assert=require('node:assert/strict'),m=require('./skeleton.json'),s=require('./live.js')(m)
const data=fs.readFileSync('samples.bin'),a=new Float64Array(data.buffer,data.byteOffset,data.length/8)
const read=j=>a.subarray(j*6585,(j+1)*6585)
const lines=['tick,blocked,linear_blocked,ratio_min,ratio_max'],rest=read(0)
for(let j=0;j<a.length/6585-.5;j+=.5){
 let x=read(Math.floor(j)),row=Number.isInteger(j)?x:x.map((v,i)=>(v+read(Math.ceil(j))[i])*.5),q=row.slice(0,104);q.rock=row[104];assert(q.rock>=-9.00001&&q.rock<=1e-7)
 assert(q.every((v,i)=>v>=s.axes[i].min-1e-8&&v<=s.axes[i].max+1e-8))
 let {p,r}=s.fk(q),{b,blocked}=s.body(p,r),k=105,low=Infinity,high=0
 const parts=[20,6,8,33,8,33].map(n=>Array.from({length:n},(_,i)=>Array.from({length:20},(_,l)=>{
 for(let d of i?[l===19?-57:3,-60]:[l===19?-57:3]){
 let len=u=>Math.hypot(...[0,1,2].map(o=>u[k+o]-u[k+d+o])),ratio=len(row)/len(rest)
 low=Math.min(low,ratio);high=Math.max(high,ratio)}
 k+=3;return Array.from(row.slice(k-3,k))})))
 let fail=s.validate(parts,b);assert(!fail&&!blocked&&low>=.603&&high<=1.65,'audit '+j)
 lines.push([j,blocked,fail,low.toFixed(6),high.toFixed(6)].join(','))
 if(fail||blocked||low<.5||high>1.65)console.log(j,blocked,fail,low,high)
}
fs.writeFileSync('audit.csv',lines.join('\n')+'\n')
assert(lines.every(l=>l.startsWith('tick')||l.includes(',0,0,')))
