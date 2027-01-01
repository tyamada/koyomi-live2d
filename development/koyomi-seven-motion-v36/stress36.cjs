const fs=require('fs'),{playback,pairs,parts}=require('./runtime36.cjs')
const {gap,norm3}=require('./solid.js')

const fix=true,rows=[]; const dir=process.argv[2]
fs.mkdirSync(dir,{recursive:true})
for (const [id,[first,delay,events,lanes]] of require('./cases36.cjs').entries()){
 if(process.argv[4]&&!process.argv[4].split(",").includes(String(id)))continue; if(id%4!==Number(process.argv[3]))continue
 try{
 if(dir==="before"&&id>=40)continue
 const plan=dir==="before"?require("./settled.cjs").sequence(first,delay,events):playback(first,delay,events,lanes,JSON.parse(fs.readFileSync("solutions/"+id+".json")))
 let mv=0,old=[0,0,0],when=0
 let wrist=null,step=0,loadstep=0
 let min=Infinity,pair,tick,bad=0,L=1,H=0,M=100,Y=1,F=0
 const X=[],Z=[],samples=[],loads=[]
 for(let k=0;k<=plan.end;k++){
  const {p,shapes}=plan.at(k)
  if(wrist){
   let vel=p.Rw.map((v,j)=>v-wrist[j])
   if(k>1&&norm3(vel,old)>mv){mv=norm3(vel,old);when=k}
   old=vel
  }
  if(wrist)step=Math.max(step,norm3(wrist,p.Rw));wrist=p.Rw
  let low=Infinity
  for(const [i,j] of pairs){
   const d=gap(shapes[i],shapes[j])
   if(d<min){min=d;pair=parts[i]+'-'+parts[j];tick=k}
   low=Math.min(low,d)
  }
  bad+=+(low<=0)
  X.push({...p,Rfoot:[139-180.22,169-180.22,532],Lfoot:[192-180.22,221-180.22,532]})
  Z.push({...Object.fromEntries(Object.entries(p).map(([id,[x,y,z]])=>[id,[z,y]])),Rfoot:[-3,38,532],Lfoot:[-3,38,532]})
  if(fix)samples.push(shapes.flatMap(q=>[...q.a,...q.b,q.r]))
 }
 for(let k=0;k<=plan.end;k++){
  const [x,z]=[X,Z].map(arr=>force(t=>arr[Math.min(plan.end,Math.max(0,Math.round(t*120)))],k/120))
  L=Math.min(L,x.left);H=Math.max(H,x.left);M=Math.min(M,z.cop+3,38-z.cop);Y=Math.min(Y,z.vertical);F=Math.max(F,Math.hypot(x.friction,z.friction))
  if(k)loadstep=Math.max(loadstep,Math.abs(loads[k-1][0]-x.left))
  loads.push([x.left,x.com,z.com,x.cop,z.cop])
 }

 console.log([id,min,pair,tick,L,H,M,Y,F,step,loadstep,mv,when].map(v=>typeof v==='number'?+v.toFixed(12):v).join(','))
 if(dir!=='before')fs.writeFileSync(dir+'/'+id+'.json',JSON.stringify({samples,loads}))
 }catch(e){console.log(id+',ERROR,'+e.message.split('\n')[0].replaceAll(',',' '))}
}
