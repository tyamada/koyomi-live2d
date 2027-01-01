const {ticker,launch,period}=require('./cadence42.cjs')
if(require('node:worker_threads').isMainThread){
 launch(__filename,process.argv.slice(2))
 return
}
const waitUntil=ticker(),runId=Number(process.argv[2]||1)
const now=()=>performance.now(),cold=now()
const {stream}=require('./runtime46.cjs')
const startup=now()-cold
const fs=require('node:fs'),cases=require('./cases38.cjs')
function run(i,pace){
 const [m,d,arms,g]=cases[i],init=now(),q=stream(m,d),setup=now()-init
 let rows=[],j=0,l=0,last=0
 if(pace)waitUntil.enter()
 try{
 const start=now()+2
 for(let tick=0;tick<=q.start+arms.at(-1)[0]+160;tick++){
  const f=tick-q.start,scheduled=start+tick*period
  if(pace)waitUntil(scheduled)
  const before=now()
  const id=arms[j]?.[0]===f?arms[j++][1]:null,updates=[]
  while(g[l]?.[0]===f)updates.push(g[l++].slice(1))
  const pose=q.next(id,updates)
  const ready=now()
  rows.push([i,tick,id??'',updates.length,ready-before,pace?before-scheduled:'',pace?ready-scheduled:'',pace&&last?ready-last:'',pose.bend])
  last=ready
 }
 }finally{if(pace)waitUntil.leave()}
 return {setup,rows}
}
const all=[],paced=[],build=[]
for(let i=0;i<cases.length;i++){
 const {rows,setup}=run(i,false);all.push(...rows);build.push(setup)
}
console.log('BEGIN')
for(const i of [25,27,36,47])paced.push(...run(i,true).rows)
console.log('END')
function stats(a,budget=period){
 a.sort((x,y)=>x-y)
 return {count:a.length,median:a[Math.floor(a.length*.5)],p95:a[Math.ceil(a.length*.95)-1],p99:a[Math.ceil(a.length*.99)-1],max:a.at(-1),overBudget:a.filter(x=>x>budget).length}
}
const report={unit:'ms',node:process.version,arch:process.arch,startup,period,setup:stats(build),unpaced:stats(all.map(r=>r[4])),inputCPU:stats(all.filter(r=>r[2]!=='').map(r=>r[4])),pacedCPU:stats(paced.map(r=>r[4])),startDelay:stats(paced.map(r=>r[5])),readyFromSchedule:stats(paced.map(r=>r[6])),nextPoseFromReceipt:stats(paced.flatMap((r,i)=>r[2]===''?[]:[period+paced[i+1][6]-r[5]]),2*period),completionFromReceipt:[25,27,36,47].map(i=>{const a=paced.filter(r=>r[0]===i),t=a.findLastIndex(r=>r[2]!=='');return [i,154*period+a[t+154][6]-a[t][5]]})}
fs.writeFileSync('latency46-'+runId+'.json',JSON.stringify(report,null,2)+'\n')
fs.writeFileSync('paced46-'+runId+'.csv','case,tick,arm,channels,compute_ms,wake_ms,ready_ms,interval_ms,bend\n'+paced.map(r=>r.join()).join('\n')+'\n')
console.log(report)
