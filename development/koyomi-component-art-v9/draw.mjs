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
const b=fs.readFileSync(0),a=b.subarray(0,N*3),g=b.subarray(N*3,N*6),f=new Float32Array(b.buffer,b.byteOffset+6*N)
const [options,points,part]=JSON.parse(process.argv[2])
function sample(im,x,y,c){
 x=Math.max(0,Math.min(w-1.001,x));y=Math.max(0,Math.min(h-1.001,y))
 const u=Math.floor(x),v=Math.floor(y),t=x-u,s=y-v,j=(v*w+u)*3+c
 return (1-s)*((1-t)*im[j]+t*im[j+3])+s*((1-t)*im[j+w*3]+t*im[j+w*3+3])
}
const clip=x=>Math.max(0,Math.min(1,x))
function fg(i,j){let l=Math.max(i[j],i[j+1],i[j+2]);return l<122||l-Math.min(i[j],i[j+1],i[j+2])>29}
const pixels=[]
for(let n=0;n<N;n++)if(f[3*n+2]>0)pixels.push(n)
for(let [mix,red,blue,green,shade,tilt,base,edge=0,slant=0,fall=0,width=16] of options){
 const res=Buffer.from(a)
 for(let n of pixels){
  let j=3*n,x=n%w,y=Math.floor(n/w),wt=f[j+2]
  let shift=a[j+2]>a[j]?red:(a[j+1]>a[j+2]?green:blue)
  if(part==='cardigan')shift=a[j+2]>a[j]?red:(a[j+1]>a[j+2]?green:blue)
  else shift=a[j+2]>150?red:(a[j]>a[j+1]-15?blue:green)
  let rgb=[];if(part==="back"&&edge){let s=clip((edge-x-slant*(y-105))/width+.5);wt*=Math.max(s*s*(3-2*s),fall*clip((101-y)/14))}
  for(let c=0;c<3;c++){
   let z=a[j+c],q=sample(g,x+f[j],y+f[j+1],c)
   if(part==='back'){
    z+=(z-255)*base
    z*=1+shade*clip((y-110)/30)+tilt*(x-171)/35
   }
   rgb.push(z+mix*(q-z))
  }
  for(let c=0;c<3;c++){
   let v=rgb[c]+shift*(rgb[(c+1)%3]-rgb[(c+2)%3])
   res[j+c]=Math.round(255*clip((a[j+c]+wt*(v-a[j+c]))/255))
  }
  if(part!=='back'&&fg(res,j)!=fg(a,j))a.copy(res,j,j,j+3)
 }
 process.stdout.write(points?res:write(res))
}
