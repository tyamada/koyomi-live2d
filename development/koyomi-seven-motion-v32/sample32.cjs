const {selected,tests}=require('./reference32.cjs'),fs=require('fs')
for(let [i,[a,d,e]] of tests.entries())if(e.length&&i%4==+process.argv[2]){
 const q=selected(i),P=Array.from({length:q.end+1},(_,k)=>q.at(k).p)
 fs.writeFileSync('dump/'+i+'.json',JSON.stringify([a,d,e,P]))
}
