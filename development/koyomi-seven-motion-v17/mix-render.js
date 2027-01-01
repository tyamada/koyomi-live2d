const frames=[]
async function prepare(){
 const b=Uint8Array.from(atob(packed),s=>s.charCodeAt(0))
 const buffer=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
 const d=new DataView(buffer)
 for(let k=0;k<buffer.byteLength;){
  const n=d.getUint32(k,true),m=d.getUint32(k+4,true);k+=8
  let p=new Float64Array(buffer.slice(k,k+24*n));k+=24*n
  let t=new Uint16Array(buffer,k,m*3);k+=6*m
  frames.push({p,t})
 }
 pick(Math.min(2,masks.length-1))
}
function renderBody(){
 if(!frames.length)return
 const lo=Math.floor(f),hi=Math.ceil(f),alpha=f-lo
 const {p,t}=frames[meshIndex[index][lo]],next=frames[meshIndex[index][hi]].p
 const a=+$('#yaw').value*Math.PI/180,C=Math.cos(a),S=Math.sin(a)
 const W=756,H=1086,zbuf=new Float32Array(W*H).fill(-Infinity),u=ctx[0].createImageData(W,H),w=ctx[1].createImageData(W,H)
 let ox=181,oy=0
 {
  const lens=baseCamera
  const z=(+$('#yaw').value+360)%360/45,i=Math.floor(z),t=z-i
  const A=lens[i],B=lens[(i+1)%8],u=t*t*(3-2*t)
  ox=A[0]+(B[0]-A[0])*u;oy=A[1]+(B[1]-A[1])*u
 }
 const near=Math.max(0,1-Math.abs(+$('#yaw').value+90)/45)
 const enabled=true
 const gain=enabled?near*near*(3-2*near):0
 const [high,mid,ky]=calibration

 const q=new Float64Array(p.length)
 for(let k=0;k<p.length;k+=3){
  const at=(v,key)=>{
   const y=v[k+1],r=Math.min(1,Math.max(0,(y-320)/(ky-320))),s=Math.min(1,Math.max(0,(475-y)/(475-ky)))
   const weight=enabled?amounts[index][key]*gain:0
   return [v[k],y+weight*((1-r)*high[1]+r*s*mid[1]),v[k+2]+weight*((1-r)*high[0]+r*s*mid[0])]
  }
  const a=at(p,lo),b=at(next,hi)
  const x=a[0]+alpha*(b[0]-a[0]),y=a[1]+alpha*(b[1]-a[1]),z=a[2]+alpha*(b[2]-a[2])
  q[k]=16+2*ox+2*(x*C-z*S);q[k+1]=2*(oy+y);q[k+2]=2*(x*S+z*C)
 }
 for(let k=0;k<t.length;k+=3){
  const i=t[k]*3,j=t[k+1]*3,h=t[k+2]*3
  let x=q[i],y=q[i+1],z=q[i+2],ax=q[j]-x,ay=q[j+1]-y,az=q[j+2]-z,bx=q[h]-x,by=q[h+1]-y,bz=q[h+2]-z
  let nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx
  if(nz<=0)continue
  const light=.53+.54*Math.max(0,(.74*nz-.43*nx-.50*ny)/Math.hypot(nx,ny,nz))
  const ex=Math.min(W-1,Math.ceil(Math.max(x,q[j],q[h]))),ey=Math.min(H-1,Math.ceil(Math.max(y,q[j+1],q[h+1]))),sx=Math.max(0,Math.floor(Math.min(x,q[j],q[h])))
  const A=Math.hypot(bx,by)*.83/nz,B=Math.hypot(ax,ay)*.83/nz,D=Math.hypot(bx-ax,by-ay)*.83/nz
  for(let r=Math.max(0,Math.floor(Math.min(y,q[j+1],q[h+1])));r<=ey;r++)for(let l=sx;l<=ex;l++){
   let m=((l-x)*by-(r-y)*bx)/nz,n=((r-y)*ax-(l-x)*ay)/nz
   if(m< -1e-9||n< -1e-9||m+n>1.000000001)continue
   let depth=z+az*m+bz*n,idx=r*W+l
   if(zbuf[idx]>=depth)continue
   zbuf[idx]=depth;idx*=4
   const edge=m<A||n<B||1-m-n<D
   u.data[idx]=edge?44:192*light;u.data[idx+1]=edge?88:224*light;u.data[idx+2]=edge?117:248*light;u.data[idx+3]=255
   w.data[idx]=66*light;w.data[idx+1]=181*light;w.data[idx+2]=171*light;w.data[idx+3]=255
  }
 }
 ctx[0].putImageData(u,0,0);ctx[1].putImageData(w,0,0)
 $('#before').textContent=(t.length/3).toLocaleString('ja-JP')+' 面'
 $('#after').textContent=(p.length/3).toLocaleString('ja-JP')+' 頂点'
}
