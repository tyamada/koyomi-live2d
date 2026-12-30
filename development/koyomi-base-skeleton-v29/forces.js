function contactForces(m){
const mass={Skull:9,Chest:25,Waist:14,Pelvis:10}
for(let side of ['.R','.L'])for(let [k,w] of Object.entries({Shoulder:1.5,Elbow:2.5,Palm:1,Hip:5,Knee:7,Ankle:3,Ball:1}))mass[k+side]=w
function inspect(rows,hz=60,height=1.60,share=.55){
 const gravity=9.81*m.height/height
 return rows.map(({p,g,t,q},i)=>{
 const a=rows[Math.max(0,i-1)].p,b=rows[Math.min(rows.length-1,i+1)].p
 let norm=0,moment=0,fz=0,fx=0,mx=0
 for(let [k,w] of Object.entries(mass)){
 const [x,y,z]=p[k],acc=j=>(a[k][j]+b[k][j]-2*p[k][j])*hz*hz/gravity
 let N=w*(1+acc(1)),T=w*acc(2),X=w*acc(0)
 norm+=N;fz+=T;fx+=X
 moment+=z*N-y*T;mx+=x*N-y*X
 }
 // Transfer load after the pelvis settles. Advance mid-rise support and ease into the final share.
 let v=Math.min(1,Math.max(0,2*t-1)),r=v+(.04+.008*Math.exp(-((v-.61)**2)/.012)+.55*v**8)*v*(1-v),load=share*r*r*(3-2*r)
 let cop=(moment/norm-load*p.Pelvis[2])/(1-load)
 const x=mx/norm/(1-load)
 const margin=g.seat?Math.min(cop+93,99-cop):Math.min(...g.hull.map(([u,v],j)=>{
 const [a,b]=g.hull[(j+1)%g.hull.length]
 return ((a-u)*(cop-v)-(b-v)*(x-u))/Math.hypot(a-u,b-v)
 }))
 return {i,t,n:norm/100,mu:Math.hypot(fx,fz)/norm/(1-load),cop,x,margin,load,static:g.margin,heel:p['Heel.L'][0]}
 })
}
return inspect
}
if(typeof module!=='undefined')module.exports=contactForces
