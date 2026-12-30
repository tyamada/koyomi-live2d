// Compare the controller against the independent phase sweep, including short stops.
const m=require('./skeleton.json'),make=require('./live.js'),inspect=require('./forces.js')(m),assert=require('node:assert/strict')
let records=require('fs').readFileSync('reversal.csv','utf8').trim().split('\n').slice(1)
for(let index of [175,176,177,193,227,277,278,279,280,281,282,283,284,286,1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 48, 55, 59, 61, 85, 183, 207, 209, 228, 233, 235, 238, 239, 240, 241, 242, 243, 244, 245, 246, 248, 292, 322, 323, 324, 325, 326, 327, 328, 329, 330, 345, 346, 347, 348, 350, 351, 352, 353, 419, 420, 448, 454]){
 const [dir,cut,margin,mu,,,stop]=records[index-1].split(',').map(Number)
 let s=make(m),key=()=>{for(let [k,v] of Object.entries(m.steps['着座']))s.set(k,v)}
 key()
 if(dir<0){for(let i=0;i<228;i++)s.tick();s.target.fill(0)}
 let rows=[],record=a=>{assert(!s.warning);rows.push({p:a.p,t:a.progress,g:a.ground})}
 record(s.current)
 for(let i=0;i<cut;i++)record(s.tick())
 if(dir>0)s.target.fill(0);else key()
 let last=0
 for(let i=1;i<=300;i++){
  let prior=s.current.progress
  record(s.tick())
  if(last===0&&(prior===s.current.progress||s.current.progress===0||s.current.progress===1))last=i
  if(s.current.progress===(dir>0?0:1))break
 }
 let f=inspect(rows,60,1.75)
 console.log(dir,cut,last,stop,Math.min(...f.map(a=>a.margin)).toFixed(4),margin,Math.max(...f.map(a=>a.mu)).toFixed(4),mu)
 assert.equal(last,stop)
 assert.equal(s.current.progress,dir>0?0:1)
 assert(Math.abs(Math.min(...f.map(a=>a.margin))-margin)<.00006)
 assert(Math.abs(Math.max(...f.map(a=>a.mu))-mu)<.00006)
}
