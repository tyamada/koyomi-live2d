const {playback,normalize}=require('./runtime34.cjs'),fs=require('fs')
for(const [i,[m,d,events,g]] of require('./cases34.cjs').entries()){
 if(i%4!==+process.argv[2])continue
 let q=playback(m,d,events,g),a=normalize(events),t=q.start+a.at(-1)[0]
 fs.writeFileSync('raw/'+i+'.json',JSON.stringify([m,d,a,g,Array.from({length:q.end+1},(_,j)=>q.at(j).p)]))
}
