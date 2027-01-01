const {isMainThread}=require('node:worker_threads')
const {period,launch}=require('./ticker39.cjs')
function ticker(){
 if(isMainThread)throw Error('Dedicated worker required')
 const clock=require('./cadence42.node')
 function mode(value){
  const status=clock.setMode(value)
  if(status!==0)throw Error('Worker timing policy unavailable: '+status)
 }
 const wait=deadline=>{
  let left
  while((left=deadline-performance.now())>0)clock.waitMs(Math.min(50,left))
 }
 wait.enter=()=>mode(true)
 wait.leave=()=>mode(false)
 return wait
}
module.exports={period,launch,ticker}
