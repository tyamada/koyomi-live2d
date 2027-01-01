// The wrist correction is a Bernstein surface in arm weights. Shoulder
// motion cancels its first moment; the head provides a small counter-tilt.
const {main:coeff,side,depth}=require('./control50.json')
const binom=[[],[],[],[3,3,1],[4,6,4,1],[5,10,10,5,1],[6,15,20,15,6,1]]
const scratch=new Float64Array(19)
module.exports=function steer(p,a,b,u,ext,reach){
 const R=p.Rw,C=p.head,G=p.belt,A=p.Rh,D=p.Lh
 const x=R[0]+65,y=R[1]-250
 const mix=[1,a,u,a*u,a*a,u*u,x/60,y/100,C[0]/20,(R[2]-10)/50,a*a*a,u*u*u,a*u*u,a*a*u,
  G[0]/10,(G[0]/10)**2,(G[0]/10)**3,(A[0]+40.58)/10,(D[0]-40.16)/10,C[0]*a/10,C[0]*u/10,G[0]*a/10,G[0]*u/10,(C[1]-51)/15,x*x/900,y*y/4900]
 let s=0
 for(let n=3;n<=6;n++){
  let pow=1
  for(let j=n-1;j>=0;j--){scratch[s+j]=pow;pow*=1-b}
  pow=1
  for(let j=0;j<n;j++){pow*=b;scratch[s++]*=pow*binom[n][j]}
 }
 let dx=0,dy=0,dz=0,hx=0,hz=0,drift=0,k=0
 for(let i=0;i<mix.length;i++){
  if(i===6)for(let h=0;h<12;h++){
   const t=h<10?a:u, c=coeff[k++],w=h<8?ext[h]:(h%2?3*t*t*(1-t):3*t*(1-t)*(1-t))
   dx+=c[0]*w;dy+=c[1]*w;dz+=c[2]*w
   hx+=c[3]*w;hz+=c[4]*w;drift+=c[5]*w
  }
  if(!b){if(i===6)break;k+=i===0?6:3;continue}
  const n=i===0?6:i<6?3:i<14?5:4,start=n===3?0:n===4?3:n===5?7:12
  for(let j=0;j<n;j++){
   const c=coeff[k++],w=scratch[start+j]*mix[i]
   if(i<6){dx+=c[0]*w;dy+=c[1]*w;dz+=c[2]*w}
   hx+=c[3]*w;hz+=c[4]*w;drift+=c[5]*w
  }
 }
 // Counterbalance lateral movement during greeting and bow transitions.
 const factors=[1,mix[14],C[0]/20,mix[7],a*u,mix[23],mix[6],mix[9],a*a,u*u,mix[15]]
 let at=0
 for(const t of [a,u]){
  if(!t){at+=33;continue}
  const v=1-t,p1=4*t*v*v*v,p2=6*t*t*v*v,p3=4*t*t*t*v
  for(const r of factors){
   hx+=side[at++]*p1*r+side[at++]*p2*r+side[at++]*p3*r
  }
 }
 dz+=reach
 if(reach){
  const factors=[1,a,b,u,mix[14],mix[23]]
  for(let i=0;i<6;i++){
   const w=reach*factors[i]/20
   hz+=depth[i][0]*w;drift+=depth[i][1]*w
  }
 }
 // Open the elbows symmetrically through the shallow bow.
 const flare=12*u*(1-u)**6
 p.Re[0]-=flare;p.Le[0]+=flare
 R[0]+=dx;R[1]+=dy;R[2]+=dz
 C[0]+=hx;C[2]+=hz+drift
 for(const q of [p.Rs,p.Ls]){
  q[0]-=(1.15*dx+13*hx)/17.7
  q[1]-=1.15*dy/17.7
  q[2]-=(1.15*dz+13*hz)/17.7
 }
}
