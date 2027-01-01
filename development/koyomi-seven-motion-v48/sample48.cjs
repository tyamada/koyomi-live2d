const {single,playback}=require('./runtime48.cjs')
const fs=require('fs')
const view=process.argv[2]==='base'?null:Number(process.argv[2])
const rows=[]
function save(q){rows.push(q.shapes.flatMap(s=>[...s.a,...s.b,s.r]))}
for(let k=0;k<=456;k++)save(single(1,k,view))
const q=playback(...require('./cases38.cjs')[27],view)
for(let k=0;k<=q.end;k++)save(q.at(k))
fs.writeFileSync('pose'+process.argv[2]+'.json',JSON.stringify(rows))
