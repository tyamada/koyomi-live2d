const {playback,normalize}=require('./runtime35.cjs'),assert=require('node:assert/strict')
const diff=(a,b)=>Math.max(...Object.keys(a.p).map(k=>Math.hypot(...a.p[k].map((x,j)=>x-b.p[k][j]))),Math.abs(a.hand-b.hand),Math.abs(a.bend-b.bend))
for(const [i,[m,d,input,g]] of require('./cases34.cjs').entries()){
 if(i%4!==+process.argv[2])continue
 const e=normalize(input),last=e.at(-1),q=playback(m,d,input,g),r=playback((m+1)%3,d,[last],g),t=q.start+last[0]
 let after=0,pre=0,first=0
 for(let k=t+154;k<=q.end;k++)after=Math.max(after,diff(q.at(k),r.at(k)))
 for(let j=0;j<e.length;j++){
  const cut=q.start+e[j][0],p=playback(m,d,e.slice(0,j),g)
  for(let k=Math.max(0,cut-1);k<=cut;k++)pre=Math.max(pre,diff(p.at(Math.min(p.end,k)),q.at(k)))
  if(diff(p.at(Math.min(p.end,cut+1)),q.at(cut+1))>1e-9)first++
 }
 console.log([i,input.length,e.length,first,pre,diff(q.at(t+153),r.at(t+153)),after].join(','))
 assert(after<1e-8&&pre<1e-8)
}
