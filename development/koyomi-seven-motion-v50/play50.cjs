// One worker per player. A caller can send commands while the worker waits.
const {isMainThread,Worker,workerData,parentPort,receiveMessageOnPort}=require('node:worker_threads')
const {ticker,period}=require('./cadence42.cjs')
function start(first,delay){
 const worker=new Worker(__filename,{workerData:{first,delay}})
 return {
  worker,
  send(arm=null,channels=[]){worker.postMessage({arm,channels})},
  stop(){worker.postMessage({stop:true})}
 }
}
module.exports={start}
if(!isMainThread && require.main===module){
 const q=require('./runtime50.cjs').stream(workerData.first,workerData.delay)
 const wait=ticker()
 parentPort.postMessage({ready:true,start:q.start})
 wait.enter()
 try{
 const epoch=performance.now()+period
 for(let tick=0;;tick++){
  const due=epoch+tick*period
  wait(due)
  const wake=performance.now()
  const updates=[]
  let arm=null
  for(let item;(item=receiveMessageOnPort(parentPort));){
   const cmd=item.message
   if(cmd.stop){parentPort.close();return}
   if(cmd.arm!==null)arm=cmd.arm
   updates.push(...cmd.channels)
  }
  const pose=q.next(arm,updates)
  pose.seams=new Set(pose.seams)
  parentPort.postMessage({tick,arm,pose,startDelay:wake-due,readyDelay:performance.now()-due})
 }
 }finally{wait.leave()}
}
