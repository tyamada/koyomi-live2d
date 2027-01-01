async function record(){
 const cv=document.createElement('canvas');cv.width=1200;cv.height=720
 const c=cv.getContext('2d');c.textAlign='center'
 const label=(text,x,y,size,color)=>{c.fillStyle=color;c.font='bold '+size+'px sans-serif';c.fillText(text,x,y)}
 let total=0
 for(let [i,[name,,,N]] of scenes.entries()){
  index=i;$('#yaw').value=[52,38,-66,12,26,54,42][i]
  for(f=0;f<N;f++){
   paint()
   c.fillStyle='#edf3f6';c.fillRect(0,0,1200,720)
   c.fillStyle='#163348';c.fillRect(0,0,1200,68)
   label('小坂こよみ　 /　3D干渉検査　v7',242,44,25,'white')
   label(name,615,44,25,'#79e5c9')
   label((f/30).toFixed(2)+' 秒　 F'+f,1050,44,24,'white')
   for(let j=0;j<3;j++){
    const x=200+j*400;c.fillStyle='white';c.fillRect(x-190,78,380,632)
    label(['初期推定　赤は交差部位','補正後','正面の描画'][j],x,114,22,'#1f3e56')
    c.drawImage(ctx[j].canvas,x-181,124,362,543)
    label($(['#before','#after','#ratio'][j]).textContent,x,695,20,j?'#116e70':'#bc2851')
   }
   await fetch('/frame',{method:'POST',body:await new Promise(r=>cv.toBlob(r))});total++
  }
 }
 await fetch('/done',{method:'POST',body:JSON.stringify(total)})
}
record()
