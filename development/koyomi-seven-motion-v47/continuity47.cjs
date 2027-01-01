const {playback,normalize,stream}=require('./runtime47.cjs'),assert=require('node:assert/strict')
function diff(a,b){return Math.max(...Object.keys(a.p).map(k=>Math.hypot(...a.p[k].map((x,j)=>x-b.p[k][j]))),Math.abs(a.hand-b.hand),Math.abs(a.bend-b.bend),...a.right.digits.flatMap((d,i)=>d.slice(0,2).map((p,j)=>Math.hypot(...p.map((v,k)=>v-b.right.digits[i][j][k])))))}
for(const [i,[m,d,arms,g]] of require('./cases34.cjs').concat(require('./cases36.cjs'),require('./cases38.cjs')).entries()){
 if([0,1,2,0,1,3][i%6]!==+process.argv[2])continue
 const e=normalize(arms),last=e.at(-1),q=playback(m,d,arms,g),r=playback((m+1)%3,d,[last],g),t=q.start+last[0]
 let after=0,pre=0,count=0,initial=Infinity
 for(let k=t+154;k<=q.end;k++)after=Math.max(after,diff(q.at(k),r.at(k)))
 for(let j=0;j<e.length;j++){
  const cut=q.start+e[j][0],p=playback(m,d,e.slice(0,j),g)
  for(let k=Math.max(0,cut-1);k<=cut;k++)pre=Math.max(pre,diff(p.at(Math.min(p.end,k)),q.at(k)))
  const v=diff(p.at(Math.min(p.end,cut+1)),q.at(cut+1))
  if(v<=1e-9)assert.equal(e[j][1],j?e[j-1][1]:m)
  initial=Math.min(initial,v);count+=+(v>1e-9)
 }
 console.log([i,e.length,count,pre,diff(q.at(t+153),r.at(t+153)),after,initial].join())
 assert(pre===0&&after===0)
}
