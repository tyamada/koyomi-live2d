const fs=require('fs'),root=process.argv[2]||'.'
Object.assign(global,require(root+'/timing.js'),{art:require(root+'/landmarks.js'),anchors:require(root+'/anchors.js')},require(root+'/move.js'))
const {space}=require(root+'/solid.js')
const points=[[0,0,'neutral'],[0,48,'07'],[1,50,'08'],[2,60,'09'],[3,45,'left'],[3,105,'right'],[4,42,'12'],[4,116,'13'],[5,0,'15'],[5,68,'14'],[6,54,'inhale']]
fs.writeFileSync('samples.json',JSON.stringify(points.map(([i,f,n])=>({i,f,n,pre:space(i,f,false).shapes,post:space(i,f,true).shapes,p:space(i,f,true).p,views:Array.from({length:8},(_,j)=>sample(i,j,f))}))))
