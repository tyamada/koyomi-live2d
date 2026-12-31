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
const ids=[]
for(let i=0;i<N;i++)if(f[3*i+2]>0)ids.push(i)
for(let [m,tone,hue,shade,lift,offset,spread,scale,rim,border,depth,h2=hue,h3=hue] of options){
 let res=Buffer.from(a)
 for(const n of ids){
  let j=n*3,x=n%w,y=Math.floor(n/w),k=f[j+2],u=x+scale*f[j]+offset,v=y+scale*f[j+1]+spread
  let rgb=[],fall=clip((y-124)/14)*clip((190-x)/7),right=clip((x-169)/14)*clip((y-82)/15)
  for(let c=0;c<3;c++){
   let z=a[j+c],q=sample(g,u,v,c)
   z+=(q-z)*m
   z+=(255-z)*((1-right)*lift+right*tone);z*=1-rim*clip((x-border+.35*(y-95))/7)*clip((y-83)/9)*clip((114-y)/12);z*=1-depth*clip((x-160)/9)*clip((181-x)/9)*clip((y-60)/5)*clip((87-y)/14)
   rgb.push(z*(1+shade*fall*fall))
  }
  for(let c=0;c<3;c++){
   let z=rgb[c]+(rgb[2]>120?h2:rgb[0]>rgb[1]-18?h3:hue)*(rgb[(c+1)%3]-rgb[(c+2)%3])
   res[j+c]=Math.round(255*clip((a[j+c]+k*(z-a[j+c]))/255))
  }
 }
 process.stdout.write(points?res:write(res))
}
