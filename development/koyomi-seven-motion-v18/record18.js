async function record(){
 const cv=document.createElement('canvas');cv.width=1200;cv.height=720
 const c=cv.getContext('2d');c.textAlign='center'
 const label=(text,x,y,size,color)=>{c.fillStyle=color;c.font='bold '+size+'px sans-serif';c.fillText(text,x,y)}
 let total=0
 for(let i=0;i<4;i++){const N=meshIndex[i].length-1,name=title(i)
  index=i
  for(f=0;f<N;f++){
   paint()
   if(ctx[0].canvas.width!==756||ctx[1].canvas.width!==756||ctx[2].canvas.width!==756)throw Error("canvas")
   c.fillStyle='#edf3f6';c.fillRect(0,0,1200,720)
   c.fillStyle='#163348';c.fillRect(0,0,1200,68)
   label('小坂こよみ　 /　時差合成　v18',230,24,20,'white')
   label(name+"　｜　"+stage(),600,54,19,"#79e5c9")
   label((f/30).toFixed(2)+' 秒　 F'+f,1050,24,20,'white')
   for(let j=0;j<3;j++){
    const x=200+j*400;c.fillStyle='white';c.fillRect(x-190,78,380,632)

    label((['三角形の配置','回転表示','正面固定'])[j],x,114,22,'#1f3e56')
    const width=378;c.drawImage(ctx[j].canvas,x-width/2,124,width,543)
    label($(['#before','#after','#ratio'][j]).textContent,x,695,20,j?'#116e70':'#bc2851')
   }
   await fetch('/frame',{method:'POST',body:await new Promise(r=>cv.toBlob(r))});total++
  }
 }
 await fetch('/done',{method:'POST',body:JSON.stringify(total)})
}
ready.then(record)
