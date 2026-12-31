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
let res=Buffer.from(a),ring=new Uint8Array(N)
const [dots,face,mix,stop,mixMode,wrists,keep]=JSON.parse(process.argv[2]),g=b.subarray(3*N,6*N),f=new Float32Array(b.buffer,b.byteOffset+6*N)
const clip=x=>Math.max(0,Math.min(1,x))
function sample(im,x,y,c){
 const u=Math.floor(x),v=Math.floor(y),t=x-u,s=y-v,j=(v*w+u)*3+c
 return (1-s)*((1-t)*im[j]+t*im[j+3])+s*((1-t)*im[j+w*3]+t*im[j+w*3+3])
}
function fg(i,j){let l=Math.max(i[j],i[j+1],i[j+2]);return l<122||l-Math.min(i[j],i[j+1],i[j+2])>29}
for(let n=0;n<N;n++){
 let x=n%w,y=Math.floor(n/w),j=3*n,t=10*n,A=f[t+4]*face,B=f[t+5]*mix
 if(!A&&!B&&!f[t+6])continue
 for(let c=0;c<3;c++){
  let z=a[j+c]
  if(A)z+=A*(sample(g,x+f[t],y+f[t+1],c)-z)
  if(B)z+=B*(sample(g,x+f[t+2],y+f[t+3],c)-z)
  z+=f[t+6]*f[t+7+c]
  res[j+c]=Math.round(Math.max(0,Math.min(255,z)))
 }
}
for(let [u,v] of dots){
 for(let x=Math.floor(u)-6;x<=u+6;x++)for(let y=Math.floor(v)-6;y<=v+6;y++){
  let r=Math.hypot(x-u,y-v),alpha=clip(3.83-r),core=clip(2.52-r),j=3*(y*w+x)
  if(r<5.3)ring[y*w+x]=1; if(r>3.15&&r<5.75){
   let ang=Math.atan2(y-v,x-u),weight=clip((5.75-r)/1.7)*(mixMode?0.12:1)
   for(let c=0;c<3;c++){
    let z=[-.34,-.17,0,.17,.34].map(q=>sample(a,u+6*Math.cos(ang+q),v+6*Math.sin(ang+q),c)).sort((x,y)=>x-y)[2]
    res[j+c]=Math.round(res[j+c]*(1-weight)+weight*z)
   }
  }
  for(let c=0;c<3;c++)res[j+c]=Math.round((1-alpha)*res[j+c]+alpha*(255+([53,15,6][c]-255)*core))
 }
}
for(let n=stop*w;n<N;n++){let j=n*3;if(!ring[n]&&fg(res,j)!=fg(a,j))a.copy(res,j,j,j+3)}
const before=Buffer.from(res)
for(let [u,v,strength] of wrists){
 for(let x=Math.floor(u)-20;x<u+20;x++)for(let y=Math.floor(v)-20;y<v+20;y++){
  const r=Math.hypot(x-u,y-v),j=(y*w+x)*3,alpha=clip((r-5)/2)*clip((19-r)/4)*strength
  if(!alpha)continue
  function L(dx,dy){let i=j+(dx+w*dy)*3;return .3*before[i+2]+.6*before[i+1]+.1*before[i]}
  let gx=L(1,0)-L(-1,0),gy=L(0,1)-L(0,-1),d=Math.hypot(gx,gy)+.01
  for(let c=0;c<3;c++){
   let z=0
   for(let q of [-1.6,-.8,.8,1.6])z+=.25*sample(before,x-q*gy/d,y+q*gx/d,c)
   res[j+c]=Math.round(before[j+c]+alpha*(z-before[j+c]))
  }
  if(fg(res,j)!=fg(a,j))before.copy(res,j,j,j+3)
 }
}
for(let [u,v,r] of keep)for(let y=Math.floor(v-r);y<=v+r;y++)for(let x=Math.floor(u-r);x<=u+r;x++){
 if(Math.hypot(x-u,y-v)<=r){const j=3*(y*w+x);a.copy(res,j,j,j+3)}
}
process.stdout.write(write(res))
