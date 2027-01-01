// Numerical v42 comparison input only. Not imported by the v43 player.
const fs=require('node:fs')
const src=fs.readFileSync(process.argv[2],'utf8')
const ref={exports:{}}
const local=name=>{
 if(name!=='./solid.js')return require(name)
 const {space,...rest}=require(name)
 const {parts,seams}=require('./neutral43.json')
 return {...rest,space(...args){return {...space(...args),shapes:parts.map(id=>({id})),seams:new Set(seams)}}}
}
const {cache,combine,space}=new Function('require','module',src+'\nreturn {cache,combine,space}')(local,ref)
const out=[]
for(let k=0;k<=456;k++){
 cache[1][k]=space(1,k/4)
 out.push(combine(1,k,[0,k,0,0,0,0,0],true,false,Array(7).fill(1),2).shapes.flatMap(x=>[...x.a,...x.b,x.r]))
}
require('fs').writeFileSync('pose42.json',JSON.stringify(out))
