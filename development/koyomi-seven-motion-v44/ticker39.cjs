// Worker-only precision mode. Do not spin on a UI thread.
const {isMainThread,Worker}=require('node:worker_threads')
const period=1000/120
function ticker(){
 if(isMainThread) throw Error('Use a dedicated worker')
 const wait=new Int32Array(new SharedArrayBuffer(4))
 let guard=3.5
 return deadline=>{
  const left=deadline-performance.now()
  if(left>guard+.1){
   Atomics.wait(wait,0,0,left-guard)
   const jitter=performance.now()-(deadline-guard)
   guard=Math.min(period,Math.max(3.5,guard*.997,2*jitter+.5))
  }
  while(performance.now()<deadline){}
 }
}
function launch(file,args){
 return new Worker(file,{argv:args})
}
module.exports={ticker,launch,period}
