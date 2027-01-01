// Artwork coordinates: +x viewer right, +y down, +z toward the front.
// Smooth, periodic, view-dependent foreshortening. Null = physical space.
// Entries are changes to the projected u coordinate of wrist and elbow,
// and yaw of the long axis of the palm (degrees in world space).
const knots=[
 [-1,0,0],[25.8,1.5,45],[-4.5,-19,90],[-104,-73,135],
 [-4,0,0],[-19.5,0,45],[0,0,90],[-57,-7,-45]
]
function sample(deg){
 const t=((deg%360+360)%360)/45,i=Math.floor(t),r=t-i
 const a=knots[i],b=knots[(i+1)%8],h=r*r*(3-2*r)
 return a.map((x,j)=>x+(b[j]-x)*h)
}
function axes(roll,twist,yaw){
 const c=Math.cos(roll),s=Math.sin(roll),a=Math.cos(yaw),b=Math.sin(yaw)
 const m=Math.cos(twist),n=Math.sin(twist)
 return [[a*c*m+b*n,s*m,-b*c*m+a*n],[-a*s,c,b*s],[b*m-a*c*n,-s*n,a*m+b*c*n]]
}
function solve(p,roll,weight,view=null,stream=false){
 const w=Math.min(1,Math.max(0,weight)),v=view===null?[0,0,45]:sample(view)
 const phi=view*Math.PI/180,cs=Math.cos(phi),sn=Math.sin(phi)
 const t=Math.max(0,(w-.18)/.82), depth=stream?0:28.96*t*t*t
 const wrist=[p.Rw[0]+cs*v[0]*w,p.Rw[1]-1.59*w*Math.max(0,-sn),p.Rw[2]+depth-sn*v[0]*w]
 const elbow=[p.Re[0]+cs*v[1]*w,p.Re[1],p.Re[2]-sn*v[1]*w]
 // At the far-arm back view keep the elbow outside the ribs.
 if(view!==null){
  const deg=(view%360+360)%360
  const arc=deg>135&&deg<180?Math.sin((deg-135)*Math.PI/45)**2:0
  const bias=Math.max(0,Math.min(1,-cs*sn*2))*Math.max(0,sn)*1.41421356237
  for(const point of [elbow,wrist]){point[0]-=sn*71*bias*w+10*arc*w;point[2]-=cs*71*bias*w}
 }
 const angles=[roll-.085*w,1.32*w,v[2]*w*Math.PI/180]
 const [U,V,N]=axes(...angles)
 const point=(x,y,z=0)=>[wrist[0]+x*U[0]+y*V[0]+z*N[0],wrist[1]+x*U[1]+y*V[1]+z*N[1],wrist[2]+x*U[2]+y*V[2]+z*N[2]]
 const digits=[]
 for(let i=0;i<4;i++){
  const root=(i-1.5)*5.05
  digits.push([point(root,26),point(root*1.08+.65,[46,53,51,44][i],w*[.3,1.1,.6,-.4][i]),2.32])
 }
 digits.push([point(7-4*w,13+3*w,6*w),point(13+3*Math.sin(Math.PI*w)-7*w*w,24+10*w*w,10*w),2.8])
 return {wrist,elbow,angles,palm:point(0,22),digits,normal:N}
}
module.exports={solve}
