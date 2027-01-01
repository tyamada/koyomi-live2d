const {playback,normalize}=require('./runtime36.cjs')
const ranges=require('./ranges35.json')
const diff=(a,b)=>Math.max(...Object.keys(a.p).map(k=>Math.hypot(...a.p[k].map((x,j)=>x-b.p[k][j]))),Math.abs(a.hand-b.hand),Math.abs(a.bend-b.bend))
for(const [i,[m,d,input,g]] of require('./cases36.cjs').entries()){
 if(i%4!==+process.argv[2]||i<+process.argv[3]||i>=+process.argv[4])continue
 const e=normalize(input),last=e.at(-1),q=playback(m,d,input,g,require('./solutions/'+i+'.json')),r=playback((m+1)%3,d,[last],g,require('./solutions/r'+i+'.json')),t=q.start+last[0]
 let after=0,pre=0,first=0,hit=0
 for(let k=t+154;k<=q.end;k++)after=Math.max(after,diff(q.at(k),r.at(k)))
 const h=require('./solutions/h'+i+'.json')
 const times=[...new Set([...e,...g].map(x=>x[0]))].sort((a,b)=>a-b)
 let j=0
 for(const u of times){
  const a=e.filter(v=>v[0]<u),c=g.filter(v=>v[0]<u),cut=q.start+u
  const known=JSON.stringify([m,d,a,c]) in ranges
  if(known)hit++
  const p=playback(m,d,a,c,known?{}:h[j++])
  for(let k=Math.max(0,cut-1);k<=cut;k++)pre=Math.max(pre,diff(p.at(Math.min(p.end,k)),q.at(k)))
  if(e.some(v=>v[0]===u)&&diff(p.at(Math.min(p.end,cut+1)),q.at(cut+1))>1e-9)first++
 }
 console.log([i,e.length,first,pre,diff(q.at(t+153),r.at(t+153)),after,hit].join(','))
}
