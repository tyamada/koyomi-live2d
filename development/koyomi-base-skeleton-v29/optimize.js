const fs=require("fs"),s=require("./live.js")(require("./skeleton.json"));
const ids=[24,65].flatMap(k=>Array.from({length:9},(_,j)=>k+j))
for(let [k,a] of Object.entries(require('./poses.json')['両腕交差']))s.set(k,a)
const target=ids.map(i=>s.target[i])
let seed=134,rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
function cost(a){
 let e=target.map((x,i)=>x-a[i]),loss=Math.max(...e.map(Math.abs))**2+.1*e.reduce((r,v)=>r+v*v,0)
 for(let j=0;j<=24;j++){
 let t=1-j/32,q=s.target.map(()=>0)
 ids.forEach((k,i)=>q[k]=a[i]*t+4*t*(1-t)*a[i+18])
 let {p,r}=s.fk(q),b=s.body(p,r).b
 if(!j)loss+=3*Math.max(0,87-p['Wrist.R'][0]+p['Wrist.L'][0])**2
 for(let i of [3,4,5,9,10,11])for(let l of (i<6?[0,1,2,9,10,11]:[0,1,2]))for(let [v,w] of b[i])for(let [u,h] of b[l]){
 let d=(v[0]-u[0])**2+(v[1]-u[1])**2+(v[2]-u[2])**2
 if(d<(w+h+6)**2)loss+=1.5*(w+h+6-Math.sqrt(d))**2
 }
 for(let k of ids)loss+=10*(Math.max(0,q[k]-s.axes[k].max,s.axes[k].min-q[k]))**2; if(loss>best)return loss
 }
 return loss
}
let x=require("./seed.json"),best=Infinity
for(let i=0;i<2200;i++){
 let y=x.slice()
 for(let n=0;n<1+rand()*3;n++){
 let k=Math.floor(rand()*36),a=s.axes[ids[k%18]]
 y[k]+= (rand()-.5)*(i<1500?9:3)
 if(k<18)y[k]=Math.max(a.min,Math.min(a.max,y[k]))
 }
 let v=cost(y)+.08*y.slice(18).reduce((a,b)=>a+b*b,0);if(v<best){let fail=0;for(let t of [1,.995,.99,.985,.98,.975,.97,.965,.96,.95,.9,.85,.7,.5,.3]){let q=s.target.map(()=>0);ids.forEach((k,i)=>q[k]=Math.min(s.axes[k].max,Math.max(s.axes[k].min,y[i]*t+4*t*(1-t)*y[i+18])));if(s.evaluate(q).blocked){fail++;break}}if(!fail){x=y;best=v}}
}
console.log(best,x.map(Math.round));fs.writeFileSync('fit.json',JSON.stringify(x))
