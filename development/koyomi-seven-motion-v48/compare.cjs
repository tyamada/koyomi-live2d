const current=require('./runtime48.cjs'),before=require(process.argv[2]),assert=require('node:assert/strict')
console.log('motion,views,inclusive_ticks,identical')
for(let i=0;i<7;i++){
 let n=0
 for(let t=0;t<=4*scenes[i][3];t++)for(let v of [null,0,45,90,135,180,225,270,315]){
  const x=current.single(i,t,v),y=before.single(i,t,v)
  assert.deepStrictEqual(x.shapes,y.shapes);assert.deepStrictEqual(x.p,y.p);n++
 }
 console.log([scenes[i][1],9,n,n].join())
}
