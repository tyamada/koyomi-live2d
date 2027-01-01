// ms since the start of the stream. Deliver events before draining their tick.
const {stream}=require('./runtime39.cjs')
function clock(first,delay){
 const q=stream(first,delay),queue=new Map()
 let tick=0,prior=-1
 function submit(ms,arm=null,channels=[]){
  if(!Number.isFinite(ms)||ms<0)throw RangeError('time')
  const due=Math.max(q.start,tick,Math.ceil(ms*.12-1e-9))
  const e=queue.get(due)??[null,[]]
  if(arm!==null)e[0]=arm
  e[1].push(...channels)
  queue.set(due,e)
  return due
 }
 function drain(ms,emit){
  if(!Number.isFinite(ms)||ms<0||ms<prior)throw RangeError('clock')
  prior=ms
  const end=Math.floor(ms*.12+1e-9)
  for(let n=0;n<8&&tick<=end;n++){
   const i=tick,pose=q.next(...(queue.get(i)??[]))
   queue.delete(i);tick++
   emit(i,pose)
  }
  return tick<=end
 }
 return {start:q.start,submit,drain}
}
// The preplanned path retains v37's full trajectory optimizer.
module.exports={clock,planned:(...args)=>require('./runtime37.cjs').playback(...args)}
