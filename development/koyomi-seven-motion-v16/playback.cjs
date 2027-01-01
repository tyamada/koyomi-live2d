const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict')
const read=name=>fs.readFileSync(name,'utf8')
let i=0,count=0
const labels={},ctx=[0,1,2].map(()=>({createImageData:(x,y)=>({data:new Uint8ClampedArray(x*y*4)}),putImageData:im=>{assert(im.data.some(Boolean));count++}}))
const env={ctx,atob,Blob,DecompressionStream,Response,index:0,f:0,pick:()=>{},$:key=>labels[key]??={value:-90}}
vm.createContext(env)
for(let file of ['frames','strength','camera','calibration','raster'])vm.runInContext(read(file+'.js'),env)
async function main(){
 await env.prepare()
 for(let n of [110,114,134,150,172,150,120]){
  env.index=i++
  for(let f of [0,n*.2325,n*.5235,n-.25,n]){env.$('#yaw').value=((360*f/n+180)%360)-180;env.f=f;env.renderBody()}
 }
 assert.equal(count,70)
 console.log('7 motions, 35 times including 21 fractional frames, 70 buffers OK')
}
main().catch(e=>{console.error(e);process.exitCode=1})
