const fs=require('fs'),assert=require('assert/strict')
const [old,current]=['fast','release'].map(name=>require('./'+name+'.cjs').selected(23))
const lines=['tick,elapsed_s,v20_step,v21_step,v20_x,v20_y,v20_z,v21_x,v21_y,v21_z']
const w=(p,k)=>p.at(k).p.Rw
function step(p,k){return Math.hypot(...w(p,k).map((x,j)=>x-w(p,k-1)[j]))}
for(let k=343;k<=343+224;k++){
 assert(step(current,k)<=2.1301)
 lines.push([k,(k-343)/120,step(old,k),step(current,k),...w(old,k),...w(current,k)].join())
}
fs.writeFileSync('wrist21.csv',lines.join('\n')+'\n')
