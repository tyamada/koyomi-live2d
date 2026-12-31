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
for(const [mix,dx,dy,s,teal,lime,cyan,hue,limeHue,edge,armLight=0,topLight=0,cyanHue=hue,left=0,lower=0] of options){
 const res=Buffer.from(a)
 for(const n of ids){
  const j=3*n,x=n%w,y=Math.floor(n/w),wt=f[j+2],u=x+dx+s*f[j],v=y+dy+s*f[j+1]
  const upper=clip((92-y)/10)*clip((x-149)/10)*clip((188-x)/8)
  const side=clip((x-183)/10)*clip((y-75)/12)*clip((124-y)/12)
  const m=mix+(1-mix)*Math.max(upper,side)
  const rgb=[0,1,2].map(c=>sample(g,u,v,c))
  let yellow=clip((rgb[2]-80)/70),blue=clip((rgb[0]-rgb[1]+27)/25)
  let gain=yellow*lime+(1-yellow)*(blue*cyan+(1-blue)*teal)+left*clip((174-x)/10)*clip((y-83)/12)+lower*clip((x-173)/10)*clip((y-95)/16)+armLight*side+topLight*upper
  const sat=(hue*(1-blue)+cyanHue*blue)*(1-yellow)+limeHue*yellow
  for(let c=0;c<3;c++){
   let z=rgb[c]+sat*(rgb[(c+1)%3]-rgb[(c+2)%3])
   z=z*gain+edge*(z-140)*clip((150-rgb[1])/80)
   res[j+c]=Math.round(255*clip((a[j+c]+wt*m*(z-a[j+c]))/255))
  }
 }
 process.stdout.write(points?res:write(res))
}
