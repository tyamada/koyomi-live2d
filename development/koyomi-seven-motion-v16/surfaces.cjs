// Record canvas paths in cell coordinates. Sample curves, check proper crossings and projected contacts.
const fs=require('fs'),{scenes,control,sample}=require('./move.js')
Object.assign(global,require('./timing.js'),{anchors:require('./anchors.js'),art:require('./landmarks.js')})
const old=process.argv[2]||'../koyomi-seven-motion-v5'
function capture(){
 let mat=[1,0,0,1,0,0],stack=[],P,all=[],clip=Infinity
 function point(x,y){let [a,b,c,d,e,f]=mat;return [a*x+c*y+e,b*x+d*y+f]}
 function line(x,y){P.push(point(x,y))}
 return {all,save(){stack.push([mat,clip])},restore(){[mat,clip]=stack.pop()},
  translate(x,y){mat=[...mat.slice(0,4),...point(x,y)]},
  scale(x,y){let [a,b,c,d,e,f]=mat;mat=[a*x,b*x,c*y,d*y,e,f]},
  rotate(t){let [a,b,c,d,e,f]=mat,l=Math.cos(t),s=Math.sin(t);mat=[a*l+c*s,b*l+d*s,c*l-a*s,d*l-b*s,e,f]},
  createLinearGradient(){return {addColorStop(){}}},beginPath(){P=[]},closePath(){},rect(x,y,w,h){P=[[x+w,y+h]]},clip(){clip=P[0][1]},
  moveTo:line,lineTo:line,quadraticCurveTo(x,y,r,s){
   let A=P.at(-1),B=point(x,y),C=point(r,s)
   for(let k=1;k<=8;k++){let t=k/8,u=1-t;P.push([u*u*A[0]+2*t*u*B[0]+t*t*C[0],u*u*A[1]+2*t*u*B[1]+t*t*C[1]])}
  },ellipse(x,y,w,h,t){this.save();this.translate(x,y);this.rotate(t);for(let k=0;k<32;k++)line(w*Math.cos(k*Math.PI/16),h*Math.sin(k*Math.PI/16));this.restore()},
  arc(x,y,r,start,end){for(let k=1;k<=16;k++)line(x+r*Math.cos(start+(end-start)*k/16),y+r*Math.sin(start+(end-start)*k/16))},
  stroke(){},fill(){
   let l=1e4,r=-1e4,t=1e4,b=-1e4
   for(let [x,y] of P){l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y)}
   all.push({P,l,r,t,b:Math.min(clip,b),id:this.id||'detail'})
  }}
}
function orient(a,b,c){return (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])}
function crossed(P){
 for(let i=0;i<P.length;i++){
 let a=P[i],b=P[(i+1)%P.length]
 for(let k=i+2;k<P.length;k++){
 let c=P[k],d=P[(k+1)%P.length]
 if(orient(a,b,c)*orient(a,b,d)<-1e-8&&orient(c,d,a)*orient(c,d,b)<-1e-8)return true
 }}
 return false
}
// Horizontal intervals at pixel centres. Curved sections are tested after transformation.
function scan(q){
 if(q.lines)return q.lines
 let lines=q.lines=[]
 for(let i=0;i<q.P.length;i++){
 let a=q.P[i],b=q.P[(i+1)%q.P.length];if(a[1]>b[1])[a,b]=[b,a]
 for(let y=Math.ceil(a[1]-.5);y+.5<Math.min(b[1],q.b);y++){
  const x=a[0]+(y+.5-a[1])*(b[0]-a[0])/(b[1]-a[1])
  if(!lines[y])lines[y]=[x,x];else {let r=lines[y];r[0]=Math.min(x,r[0]);r[1]=Math.max(x,r[1])}
 }}
 return lines
}
function overlap(a,b){
 if(a.l>=b.r||a.r<=b.l||a.t>=b.b||a.b<=b.t)return false
 let x=scan(a),y=scan(b)
 for(let k=Math.ceil(Math.max(a.t,b.t)-.5);k+.5<Math.min(a.b,b.b);k++){
  if(x[k]&&y[k]&&Math.min(x[k][1],y[k][1])-Math.max(x[k][0],y[k][0])>.5)return true
 }
 return false
}
const stats=['version,motion,angle,hz,poses,paths,crossed,outside,hand_head,hand_hand,hand_chest,hand_leg,arm_head,arm_chest,leg_leg,hand_own_sleeve,detached,hand_hidden_by_head,hand_hidden_by_sleeve,finger_overlap,thumb_overlap'],pairs=['version,motion,angle,pair,poses,first_frame,last_frame']
for(let [ver,file] of [['v5',old+'/figure.js'],['v6','figure.js']]){
 let source=fs.readFileSync(file,'utf8')
 // Instrument named drawing functions independently of colour.
 source=source.replace('function shoe(n){',"function shoe(n){c.id=n+'foot';").replace('function leg(n){',"function leg(n){c.id=n+'leg';").replace('function arm(n){',"function arm(n){c.id=n+'arm';").replace('tube(a,mid(a,e', "c.id=n+'sleeve';tube(a,mid(a,e").replace('c.translate(...w)',"c.id=n+'hand';c.translate(...w)").replace('function trunk(){',"function trunk(){c.id='trunk';").replace('let radius=',"c.id='chest';let radius=").replace('tube(plus(S,0,-6)',"c.id='neck';tube(plus(S,0,-6)").replace('function face(){',"function face(){c.id='head';").replace('oval(plus(o,-14',"c.id='features';oval(plus(o,-14")
 source=source.replace("tube(e,w,10,6.5","c.id=n+'fore';tube(e,w,10,6.5").replace("tube([x,","c.id=n+'finger'+z;tube([x,").replace("tube([-side*","c.id=n+'thumb';tube([-side*")
 const draw=new Function(source+';return figure')()
 for(let [i,[,id,,N]] of scenes.entries())for(let j=0;j<8;j++){
 let frames=Array(17).fill(0),counts=Array(17).fill(0),hist=new Map()
 for(let tick=0;tick<=N*4;tick++){let k=tick/4;
  let c=capture(),p=sample(i,j,k);draw(c,p,j,false,i,control(i,k))
  let flag=new Set(),types=new Set(),links=new Set()
  for(let [n,a] of c.all.entries()){
   counts[1]++;if(tick%4===0)frames[1]++
   if(crossed(a.P)){flag.add(2);types.add('cross:'+a.id)}
   if(a.l<0||a.r>362||a.t<0||a.b>543){flag.add(3);types.add('outside:'+a.id)}
   for(let z=0;z<n;z++){
    let b=c.all[z]
    if(a.id===b.id||!overlap(a,b))continue
    let pair=[a.id,b.id].sort().join('/')
    types.add(pair);links.add(pair)
    let group=pair.replace(/finger[0-3]|thumb/g,'hand').replaceAll('fore','arm')
    links.add(group.split('/').sort().join('/'))
    if(/finger.\/.*finger/.test(pair)&&a.id[0]===b.id[0])flag.add(15)
    if(/finger.\/.*thumb/.test(pair)&&a.id[0]===b.id[0])flag.add(16)
    if(i===0&&(j===6||j===7)&&a.id==='head'&&/Rhand/.test(group))flag.add(13)
    if(i===0&&a.id==='Rsleeve'&&/Rhand/.test(group))flag.add(14)
    let key=group.replace(/[RL]/g,'').replaceAll('sleeve','arm').split('/').sort().join('/')
    let v=['hand/head','hand/hand','chest/hand','hand/leg','arm/head','arm/chest','leg/leg'].indexOf(key)
    if(v>=0&&!(v===1&&a.id[0]===b.id[0]))flag.add(v+4)
    if(/^(Rhand\/Rsleeve|Lhand\/Lsleeve)$/.test(group))flag.add(11)
   }
  }
  for(let n of ['R','L'])for(let [a,b] of [['foot','leg'],['fore','hand'],['arm','fore'],['hand','thumb'],...Array.from({length:4},(_,z)=>['finger'+z,'hand']),['arm','sleeve']])if(c.all.some(v=>v.id===n+a)&&!types.has([n+a,n+b].sort().join('/'))){flag.add(12);types.add('gap:'+n+a)}
  counts[0]++
  for(let v of flag)counts[v]++;if(tick%4===0){frames[0]++;for(let v of flag)frames[v]++}
  for(let key of types){let r=hist.get(key)||[0,k,k];r[0]++;r[2]=k;hist.set(key,r)}
 }
 stats.push([ver,id,j*45,30,...frames].join(),[ver,id,j*45,120,...counts].join())
 for(let [key,r] of hist)pairs.push([ver,id,j*45,key,...r].join())
 }
 fs.writeFileSync('surfaces.csv',stats.join('\n')+'\n');fs.writeFileSync('pairs.csv',pairs.join('\n')+'\n')
}
