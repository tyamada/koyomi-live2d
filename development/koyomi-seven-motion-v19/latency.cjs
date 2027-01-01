const fs=require('fs'),assert=require('assert/strict')
const {tests,selected,sequence,cases}=require('./interrupt.cjs')
const distance=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]))
const rows=['case,event,from,to,tick,previous_wait_ticks,until_superseded,first_change,one_px,target_one_px,peak_error_before_next_px']
for(const [i,[a,d,events]] of tests.entries()){
 if(!events.length)continue
 const plan=selected(i)
 let prev=sequence(a,d,[])
 for(const [j,[when,b]] of events.entries()){
  const t=plan.start+when,window=events[j+1]?events[j+1][0]-when:Math.min(plan.end,prev.end)-t
  const future=sequence(a,d,events.slice(0,j+1))
  const from=j?events[j-1][1]:a
  const other=sequence(a,d,[...events.slice(0,j),[when,3-from-b]])
  const wrist=(x,k)=>x.at(k).p.Rw
  let first='',one='',target='',peak=0
  for(let k=0;k<=window;k++){
   const q=wrist(plan,t+k),v=wrist(prev,t+k),error=distance(q,v)
   assert(distance(q,wrist(future,t+k))<1e-9)
   if(!k)assert(error<1e-9)
   if(first===''&&error>1e-8)first=k
   if(one===''&&error>=1)one=k
   if(target===''&&t+k<=other.end&&distance(q,wrist(other,t+k))>=1)target=k
   peak=Math.max(peak,error)
   if(!events[j+1]&&one&&target)break
  }
  const wait=events.length===1?require('./phase.cjs').schedule(...cases[i]).change-t:''
  rows.push([i,j,from,b,t,wait,events[j+1]?window:'',first,one,target,events[j+1]?peak:''].join())
  prev=future
 }
}
fs.writeFileSync('latency.csv',rows.join('\n')+'\n')
