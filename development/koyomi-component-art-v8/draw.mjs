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
for(let [scale,mix,tone,hue,shade,h2=hue,h3=hue,ink=0,dx=0,dy=0] of options){
 let res=Buffer.from(a)
 for(let n=0;n<N;n++){
  let t=n*10,j=n*3,wt=f[t+6]
  if(!wt)continue
  let x=n%w+dx,y=Math.floor(n/w)+dy,hair=f[t+7],s=scale*clip(1-3*hair),m=mix*clip(1-3*hair),rgb=[]
  for(let c=0;c<3;c++){
   let z=sample(a,x+s*f[t],y+s*f[t+1],c)
   let q=sample(g,x+s*f[t+2]+(1-s)*f[t+4],y+s*f[t+3]+(1-s)*f[t+5],c)
   z+=m*(q-z)
   z+=(255-z)*(tone*(1-hair)+shade*hair*f[t+8]+ink*hair*clip((140-Math.max(a[j],a[j+1],a[j+2]))/90))
   rgb.push(z)
  }
  for(let c=0;c<3;c++){
   let z=rgb[c]+(rgb[2]>rgb[0]?h2:rgb[1]>rgb[2]?h3:hue)*(rgb[(c+1)%3]-rgb[(c+2)%3])*(part==='back'||part==='bangs'?hair:1)
   res[j+c]=Math.round(255*clip((a[j+c]+wt*(z-a[j+c]))/255))
  }
  if(f[t+9]&&fg(res,j)!=fg(a,j))a.copy(res,j,j,j+3)
 }
 process.stdout.write(write(res))
}
