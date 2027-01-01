// Coordinates in the original 362 by 543 cell. Draw each shoe from fixed contact anchors.
function figure(c,p,j,dots=true,i=3,u=0){
 const bow=i===2?u:0,turn=i===4?u:0
 const dark='#45314a',skin='#ffdab9',red='#ec625f',teal='#139eb2',navy='#23274c',sun='#ffda61'
 let profile=j===2||j===6,behind=j>=3&&j<=5,near=j>4?'R':'L',far=near==='R'?'L':'R'
 const plus=([x,y],a,b)=>[x+a,y+b],mid=(a,b,t=.5)=>a.map((x,i)=>x+(b[i]-x)*t)
 function path(fill,stroke=true){c.fillStyle=fill;c.fill();if(stroke){c.lineWidth=.85;c.strokeStyle=dark;c.stroke()}}
 function oval([x,y],rx,ry,fill,stroke=false,tilt=0){c.beginPath();c.ellipse(x,y,rx,ry,tilt,0,2*Math.PI);path(fill,stroke)}
 function tube(a,b,r,s,color,shadow,bulge=0){
  c.save();c.translate(...a);c.rotate(Math.atan2(a[0]-b[0],b[1]-a[1]))
  let l=Math.hypot(b[0]-a[0],b[1]-a[1]),g=c.createLinearGradient(-r,0,r,0)
  g.addColorStop(0,shadow);g.addColorStop(.29,color);g.addColorStop(.77,color);g.addColorStop(1,shadow)
  c.beginPath();c.moveTo(-r,0);c.quadraticCurveTo(-r-bulge,l*.39,-s,l);c.arc(0,l,s,Math.PI,0,true)
  c.quadraticCurveTo(r+bulge,l*.39,r,0);c.arc(0,0,r,0,-Math.PI,true);path(g);c.restore()
 }
 function shoe(n){
  const [x,y]=p[n+'a'],[l,r,b,h,t]=p[n+'foot'],color=n==='R'?red:teal
  c.beginPath();c.moveTo(l,b-11);c.quadraticCurveTo(l-1,b+1,l+9,b);c.lineTo(r-9,b);c.quadraticCurveTo(r+1,b,r,b-11);c.closePath();path('#fdfbf3')
  c.beginPath();c.moveTo(x-9,y-3);c.quadraticCurveTo(x-9,b-24,l+3,b-18);c.quadraticCurveTo(l-3,b-7,l+6,b-6);c.quadraticCurveTo((l+r)/2,b-3,r-5,b-6);c.quadraticCurveTo(r+3,b-8,r-3,b-18);c.quadraticCurveTo(x+10,b-24,x+9,y-3);c.closePath();path(color)
  oval([t+(t>h?-4:4),b-13],5,1.6,'#ffffff66')
 }
 function leg(n){
  let a=p[n+'a'],k=p[n+'k'],h=mid(p[n+'h'],p[(n==='L'?'R':'L')+'h'],.24)
  let R=n==='R',col=R?'#ff993f':'#74dfc5',sh=R?'#e97d30':'#52c5ae'
  let m=[a[0],451]
  c.save();c.beginPath();c.rect(0,0,362,m[1]+1);c.clip();tube(k,m,13,10,col,sh,5);c.restore()
  tube(m,a,10,9,col,sh)
  oval(m,9.7,14,col)
  tube(h,k,profile?24:22,14.8,R?red:teal,R?'#ce454b':'#0b819d',1)
  shoe(n)
 }
 function arm(n){
  let a=p[n+'s'],e=p[n+'e'],w=p[n+'w'],right=n==='R',color=right?red:teal,sh=right?'#c6424c':'#147f97'
  tube(a,e,13,10,skin,'#edb18d')
  tube(a,mid(a,e,.45),15.3,16.8,color,sh)
  if(n==='R'&&i<2&&(j===6||j===7))return
  lower(n)
 }
 function lower(n){
  const right=n==='R',e=p[n+'e'],w=p[n+'w'],color=right?red:teal,sh=right?'#c6424c':'#147f97'
  tube(e,w,10,6.5,skin,'#ebb18c',1)
  c.save();c.translate(...w);let side=(right?-1:1)*(behind?-1:1)
  const sign=j>=3&&j<=6?-1:1
  c.rotate((j===1||j===7?-side*.08*bow:0)+(right&&i===0&&j<2?-.15*u:0)-side*.105*(1-bow)+(right&&i<2?sign*u*Math.PI*(i?.52:1):0)+bow*.42*Math.sin(j*Math.PI/4))
  c.scale((profile?.77:j%2?.88:1)*(i===1&&right?1-.46*u:1),1)
  tube([0,0],[0,22],7,9.6,color,sh)
  // Keep the four shafts disjoint beyond the web and shift the thumb outward.
  for(let z=0;z<4;z++){let x=(z-1.5)*5.05; tube([x,26],[x*1.08-side*.65,[46,53,51,44][z]],2.32,2.08,color,sh)}
  tube([-side*7,10],[-side*13,24],3.25,2.45,color,sh)
  c.restore()
 }
 function trunk(){
  const H=mid(p.Rh,p.Lh),S=mid(p.Rs,p.Ls),x=H[0],y=H[1],w=profile?28:Math.abs(p.Rh[0]-p.Lh[0])*.45+5
  const slope=profile?0:Math.max(-.25,Math.min(.25,(p.Lh[1]-p.Rh[1])/(p.Lh[0]-p.Rh[0])))
  let a=mid(S,H,.54);a[0]+=(profile?0:(p.belt[0]-x)*.33)
  const band=(top,bot,tw,bw,ts,bs,col)=>{
   c.beginPath();c.moveTo(top[0]-tw,top[1]-tw*ts);c.lineTo(bot[0]-bw,bot[1]-bw*bs)
   c.quadraticCurveTo(bot[0],bot[1]+6,bot[0]+bw,bot[1]+bw*bs)
   c.lineTo(top[0]+tw,top[1]+tw*ts);c.quadraticCurveTo(top[0],top[1]+6,top[0]-tw,top[1]-tw*ts);path(col)
  }
  let belt=[x,p.belt[1]],wr=profile?24:29
  band(a,plus(belt,0,4),wr,w,slope*.55,slope,'#544278')
  band(plus(belt,0,-7),plus(belt,0,5),w-2,w+1,slope,slope,navy)
  let chest=mid(S,a,.5);chest[0]+=profile?(j===2?-5:5):0
  let radius=(profile?26:34)+(i===6?u:0)
  band(plus(S,0,-9),chest,profile?18:Math.abs(p.Rs[0]-p.Ls[0])*.45,radius,0,slope*.15,sun)
  band(plus(chest,0,-4),a,radius,wr,slope*.15,slope*.55,sun)
  oval(chest,radius-1,9,sun)
  tube(plus(S,0,-6),mid(S,p.head,.6),11,12,skin,'#edb290')
  oval(p.neck,13,3.5,navy)
 }
 function face(){
  let o=p.head,angle=(j-turn)*Math.PI/4,d=Math.sin(angle),z=Math.cos(angle)
  c.save();c.translate(...o);c.rotate(-.75*bow*Math.sin(j*Math.PI/4)-(i===0?.16*u*z:0));c.translate(-o[0],-o[1])
  oval(o,profile?38:34.8,41,skin,true)
  oval(plus(o,-14,-30),7,2.6,'#fff3dd',false,-.43)
  o=plus(o,0,8*bow*Math.max(0,z));for(let s of [-1,1]){
   if(s*d>-.1)oval(plus(o,s*33*z+13*d,13),5,8,skin,true)
   if(z<-.22||z<.38&&s*d<0)continue
   let x=-d*27+s*14*z
   oval(plus(o,x,9),5.7,8,'#fffaf3');oval(plus(o,x,9),4.7,7,'#8b4826');oval(plus(o,x,7),3.8,5,dark)
   oval(plus(o,x-1,5),1.8,1.8,'white');oval(plus(o,x,-4),6,1.05,dark,false,.08*s)
  }
  if(z>=-.22){
   oval(plus(o,-d*29,14),2,1.3,'#db9678')
   let [x,y]=plus(o,-d*21,24);c.beginPath();c.moveTo(x-4,y);c.quadraticCurveTo(x,y+3,x+4,y);c.strokeStyle='#9e4c45';c.lineWidth=1.15;c.stroke();if(i===5&&u>0)oval([x,y+1],4,u*5,"#903d4d")
  }
  c.restore()
 }
 // At the back, hands going forward during a bow pass behind the body.
 if(!profile)leg(far);leg(near)
 if(profile&&far==='R'&&i<2&&u>0){
  // Foreshorten the hidden arm until its outline clears the near hand.
  c.save();c.globalAlpha=Math.min(1,u*9)**2*(3-2*Math.min(1,u*9));arm(far);c.restore()
 }
 if(!profile&&j%4)arm(far)
 trunk()
 if(!profile&&!(j%4))arm(far)
 arm(near);face()
 if((j===6||j===7)&&i<2)lower('R')
 if(dots)for(let [n,x] of Object.entries(p)){
  if(n==='head'||n.endsWith('foot')||profile&&n.startsWith(far)&&!(j===2&&i<2&&u>.25&&['Re','Rw'].includes(n)))continue
  if(n==='neck'&&i===0&&j===6&&u>.8)continue
  oval(x,4.2,4.2,'white');oval(x,2.7,2.7,navy)
 }
}
