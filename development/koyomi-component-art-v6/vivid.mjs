import fs from 'node:fs'
import {crc32,deflateSync} from 'node:zlib'
const w=362,h=543,N=w*h
function write(data){
 function num(x){let a=Buffer.alloc(4);a.writeUInt32BE(x);return a}
 function chunk(s,b){let c=Buffer.concat([Buffer.from(s),b]);return Buffer.concat([num(b.length),c,num(crc32(c))])}
 let b=Buffer.alloc(N*3+h)
 for(let i=0;i<N;i++){let j=i*3+Math.floor(i/w)+1;b[j]=data[3*i+2];b[j+1]=data[3*i+1];b[j+2]=data[3*i]}
 return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',Buffer.concat([num(w),num(h),Buffer.from([8,2,0,0,0])])),chunk('IDAT',deflateSync(b)),chunk('IEND',Buffer.alloc(0))])
}
let b=fs.readFileSync(0),a=b.subarray(0,3*N)
let res=Buffer.from(a)
if(process.argv[2]=='register'){
 let flow=new Float32Array(b.buffer,b.byteOffset+3*N+2,N*2)
 for(let i=0;i<N;i++){
  let dx=flow[2*i],dy=flow[2*i+1]
  if(!dx&&!dy)continue
  let x=Math.max(0,Math.min(w-1.001,i%w+dx)),y=Math.max(0,Math.min(h-1.001,Math.floor(i/w)+dy)),k=Math.floor(y)*w+Math.floor(x)
  x%=1;y%=1
  for(let c=0;c<3;c++){
   let j=3*k+c
   res[3*i+c]=Math.round((1-y)*((1-x)*a[j]+x*a[j+3])+y*((1-x)*a[j+3*w]+x*a[j+3*w+3]))
  }
 }
}
if(process.argv[2]=='register' && process.argv[3]) for(let [x,y] of JSON.parse(process.argv[3])){for(let j=Math.floor(y)-5;j<=y+5;j++)for(let i=Math.floor(x)-5;i<=x+5;i++){let d=Math.hypot(i-x,j-y),alpha=Math.min(1,3.88-d),core=Math.max(0,Math.min(1,2.42-d));if(alpha<=0)continue;for(let c=0;c<3;c++){let k=3*(j*w+i)+c;res[k]=Math.round(alpha*(255+([52,10,4][c]-255)*core)+(1-alpha)*res[k])}}}
if(process.argv[2]=='palette'){
// Calibrate pleat hues. Preserve brightness, saturation and the order of adjacent colors.
const {x,y,ref,limit,angle,id}=JSON.parse(process.argv[3])
const swatches=new Map(),hist=new Float64Array(36)
function hsv(r,g,b){
 const v=Math.max(r,g,b),m=Math.min(r,g,b),c=v-m
 if(!c)return [0,0,v,0]
 let t=(v==r?(g-b):v==g?(b-r)+2*c:(r-g)+4*c)
 return [(t*60/c+360)%360,Math.round(c*255/v),v,c]
}
function rgb(h,v,c){
 let l=h/60,t=c*(1-Math.abs(l%2-1)),m=v-c
 return [[c,t,0],[t,c,0],[0,c,t],[0,t,c],[t,0,c],[c,0,t]][Math.floor(l)].map(u=>Math.round(u+m))
}
function bin(h){return Math.floor(Math.round(h/2)/5)%36}
for(let j=Math.trunc(y-16);j<Math.trunc(y+80);j++)for(let i=0;i<w;i++){
 const k=3*(j*w+i),[t,s,v,c]=hsv(a[k+2],a[k+1],a[k])
 if(t<81||t>=303||s<=66||v<=47)continue
 const dx=i-x,dy=j-y
 let inside=dx>=-65&&dx<=65&&dy>=-15&&dy<78
 if(id=='17'||id=='09')inside=dx>=-71&&dx<=79&&dy>=-10
 if(!inside||t<127||t>286||v<62||s<78){hist[bin(t)]++;continue}
 let group=Math.round(t*4)/4,key=group*1000+Math.floor(v/18)
 if(!swatches.has(key))swatches.set(key,{group,list:[]})
 swatches.get(key).list.push([k,t,v,c])
}
const cells=[...swatches.values()],correction=new Float64Array(361)
let score=Infinity
function estimate(d){
 let r=hist.slice(),sum=0,err=0
 for(const {group,list} of cells){let n=Math.round(group);r[bin(group+d[n])] += list.length}
 for(let v of r)sum+=v
 for(let i=0;i<36;i++)err+=Math.abs((2*r[i]+r[(i+1)%36]+r[(i+35)%36])/(4*sum)-ref[i])
 return err*.5
}
score=estimate(correction)
for(let radius of [26,18,10,6,4,3]){
 for(let round=0;round<5;round++){
 let best=score,change=null
 for(let peak=140;peak<=282;peak+=Math.max(2,radius>>1)){
 for(let delta of [-6,-4,4,6,-2,2,-1,1,-.5,.5]){
 if(Math.abs(delta)>radius*.8)continue
 let d=correction.slice()
 for(let t=peak-radius;t<=peak+radius;t++)d[t]=Math.min(18,Math.max(-18,d[t]+delta*(1-Math.abs(t-peak)/radius)))
 let e=estimate(d)
 if(e<best-.00012){best=e;change=d}
 }}
 if(!change)break
 correction.set(change);score=best
 if(score<limit-.012)break
 }
 if(score<limit-.012)break
}
for(let {group,list} of cells)for(let [k,t,v,c] of list){
 const [r,g,b]=rgb(t+correction[Math.round(group)],v,c)
 res[k]=b;res[k+1]=g;res[k+2]=r
}
}
process.stdout.write(write(res))
