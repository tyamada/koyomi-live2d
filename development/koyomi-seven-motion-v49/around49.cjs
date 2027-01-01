const {single,pairs,parts}=require('./runtime49.cjs'),{gap}=require('./solid.js')
const fs=require('fs')
let lines=['view,ticks,minimum_clearance,pair,tick']
for(let view=0;view<360;view+=5){
 let lo=Infinity,key='',k
 for(let t=0;t<=456;t++){
  let {shapes}=single(1,t,view)
  for(const [i,j] of pairs){

   const d=gap(shapes[i],shapes[j])
   if(d<lo){lo=d;key=parts[i]+'-'+parts[j];k=t}
  }
 }
 lines.push([view,457,lo,key,k].join(','))
}
fs.writeFileSync('around49.csv',lines.join('\n')+'\n')
