const assert=require('node:assert/strict')
const fs=require('node:fs')
const [first,delay,events,g]=require('./cases38.cjs')[27]
const {stream}=require('./runtime49.cjs')
const ref=stream(first,delay)
const player=require('./play49.cjs').start(first,delay)
const checks=[],rows=[],end=ref.start+events.at(-1)[0]+154
let arm=null,changes=[],sent=0
const watchdog=setTimeout(()=>{player.worker.terminate();throw Error('timeout')},30000)
player.worker.on('message',m=>{
 if(m.ready){console.log('BEGIN');return}
 if(m.tick>end)return
 const received=performance.now()
 assert.equal(m.tick,rows.length)
 assert.equal(m.arm,arm)
 checks.push([m.pose.p,arm,changes])
 rows.push([m.tick,arm??'',m.startDelay,m.readyDelay,received])
 if(m.tick===end){console.log('END');player.stop();return}
 const f=m.tick+1-ref.start
 arm=events.find(e=>e[0]===f)?.[1]??null
 changes=g.filter(e=>e[0]===f).map(e=>e.slice(1))
 if(arm!==null||changes.length){
  player.send(arm,changes)
  if(arm!==null)sent++
 }
})
player.worker.on('exit',code=>{
 clearTimeout(watchdog)
 for(const [pose,input,updates] of checks)assert.deepEqual(pose,ref.next(input,updates).p)
 assert.equal(code,0);assert.equal(rows.length,end+1);assert.equal(sent,12)
 const start=rows[end-154]
 const result={ticks:rows.length,commands:sent,channels:g.length,
  lateStarts:rows.filter(x=>x[2]>1000/120).length,
  lateReady:rows.filter(x=>x[3]>1000/120).length,
  maxStartMs:Math.max(...rows.map(x=>x[2])),maxReadyMs:Math.max(...rows.map(x=>x[3])),
  receivedSpanMs:rows[end][4]-start[4]}
 fs.writeFileSync('port49.json',JSON.stringify(result,null,2)+'\n')
 fs.writeFileSync('port49.csv','tick,arm,start_ms,ready_ms,received_ms\n'+rows.map(r=>r.join()).join('\n')+'\n')
})
