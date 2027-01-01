const fs=require('fs'),assert=require('assert/strict')
// Compare two second requests after the same explanation and greeting.
const versions=['fast','release','blend','settle','shift','change','short','flow','stable','quick','fluid','swift','smooth','settled','runtime35'].map(name=>{
 const {tests,sequence}=require('./'+name+'.cjs')
 const [a,d,e]=tests[61]
 assert.deepEqual(e.slice(0,2),[[310,0],[334,2]])
 return [2,1].map(to=>sequence(a,d,[e[0],[334,to]]))
})
const rows=['tick,elapsed_ms,v20_px,v21_px,v22_px,v23_px,v24_px,v25_px,v26_px,v27_px,v28_px,v29_px,v30_px,v31_px,v32_px,v33_px,v35_px']
const first=[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
for(let k=0;k<=24;k++){
 const values=versions.map(([p,q],i)=>{
  const a=p.at(454+k).p.Rw,b=q.at(454+k).p.Rw
  const delta=Math.hypot(...a.map((x,j)=>x-b[j]))
  if(!first[i]&&delta>=1)first[i]=k
  return delta
 })
 rows.push([454+k,k*1000/120,...values].join())
}
console.log(first)
assert(first[0]===18&&first[1]===19&&first[2]>0&&first[2]===17&&first[3]>0&&first[3]===16&&first[4]>0&&first[4]===16&&first[5]>0&&first[5]===14&&first[6]>0&&first[6]===14&&first[7]>0&&first[7]===14&&first[8]>0&&first[8]===14&&first[9]>0&&first[9]===14&&first[10]>0&&first[10]<=14&&first[11]===14&&first[12]===14&&first[13]===14&&first[14]<=14)
fs.writeFileSync('target35.csv',rows.join('\n')+'\n')
