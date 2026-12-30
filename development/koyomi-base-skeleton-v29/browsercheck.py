from pathlib import Path
s=Path('live.html').read_text()
test="""
window.requestAnimationFrame=()=>{}
const shots=[]
function capture(){draw();shots.push(cv.toDataURL())}
let clock=0
$('angle').value=90
capture()
apply(presets['着座'])
for(let i=1;i<=342;i++){
 animate(clock+=1000/90)
 if([90,171,342].includes(i))capture()
 if(i===180&&!$('forces').textContent)throw Error('meter')
}
if(live.current.progress!==1||count<0)throw Error('sit')
if(!$('delta').textContent.includes('7.550° / 7.550°'))throw Error('knee')
apply({})
for(let i=0;i<456;i++)animate(clock+=1000/120)
if(live.current.progress>1e-8)throw Error('stand')
Array.from($('presets').children).find(b=>b.textContent==='急変試験').click()
for(let i=0;i<520;i++){
 animate(clock+=1000/60)
 if(i===200&&(!live.balancing||!$('forces').textContent))throw Error('balance')
}
if(live.balancing||live.current.q.some(x=>x!==0))throw Error('return')
if(!$('fourth').textContent.includes('97.00°'))throw Error('hip')
if(!$('sixth').textContent.includes('102.04°'))throw Error('shoulder')
$('balance').click()
if($('balance').checked)throw Error('toggle')
document.body.innerHTML=shots.map(p=>'<img width="285" src="'+p+'">').join('')
document.body.dataset.ok='passed'
"""
Path('preview.html').write_text(s.replace('requestAnimationFrame(animate)\n</script>',test+'</script>'))
