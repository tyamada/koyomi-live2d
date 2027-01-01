const list=[]
for(let a=0;a<3;a++)for(let b=0;b<3;b++)if(a!==b){
 const t=[1,43,137,251,395,659][list.length]
 list.push([a,0,[[t,b]]])
}
for(let h of [1,3,11,43,72,109,137,152,153,154,155,201,378]){
 const i=list.length,a=i%3
 list.push([a,[60,-120,0][i%3],[[147,(a+1)%3],[147+h,(a+2)%3]]])
}
list.push([2,0,[[127,1],[127,0],[127,2],[128,1]]],[1,0,[[0,0],[0,2]]],[0,-67,[[116,0],[121,0],[351,2],[358,2]]],[2,0,Array.from({length:32},(_,k)=>[155+k,k%3])])
let seed=752937
const rnd=n=>((seed=Math.imul(seed,1664525)+1013904223>>>0)%n)
for(let i=0;i<17;i++){
 let a=rnd(3),id=a,t=rnd(390),d=rnd(375)-180
 list.push([a,d,Array.from({length:3+rnd(6)},()=>[t+=1+rnd(i%2?192:43),id=(id+1+rnd(2))%3])])
}
for(let i=0;i<12;i++){
 const lane=3+i%4
 list.push([i%3,0,[[72+i*5,(i+1)%3],[225+i*5,(i+2)%3]],[[51,lane,0],[133,lane,1],[148,lane,0],[301,lane,1]]])
}
for(let i=0;i<12;i++){
 let a=i%3,t=rnd(220),id=a
 list.push([a,rnd(221)-110,Array.from({length:6},()=>[t+=rnd(161)+1,id=(id+rnd(2)+1)%3])])
}
module.exports=list
