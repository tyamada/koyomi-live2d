const {playback}=require('./runtime37.cjs')
for(const [i,[m,d,e,g]] of require('./cases38.cjs').entries()){
 if(i>=24||i%3!==+process.argv[2])continue
 let start=performance.now()
 try{
 const q=playback(m,d,e,g),built=performance.now()
 q.at(q.start+e[0][0]+1)
 console.log([i,e.length,built-start,performance.now()-start,'ok'].join())
 }catch(err){console.log([i,e.length,'',performance.now()-start,'error'].join())}
}
