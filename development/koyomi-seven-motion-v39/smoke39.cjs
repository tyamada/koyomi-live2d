const assert=require('node:assert/strict')
const player=require('./player39.cjs').start(0,0)
let count=0,change=-1
player.worker.on('message',m=>{
 if(m.ready)return
 assert.equal(m.tick,count++)
 if(m.tick===3)player.send(1,[[3,.7]])
 if(m.arm!==null){
  assert.equal(m.arm,1)
  change=m.tick
 }
 if(change>=0&&m.tick===change+154)player.stop()
 if(count>300)throw Error('timeout')
})
player.worker.on('exit',code=>{
 assert(code===0&&change>3&&count>=change+155)
 console.log({count,change})
})
