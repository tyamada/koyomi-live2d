from design import *
prior={tuple(r[:4]) for r in rows('previous122')}
recover={tuple(r[:4]) for r in rows('target27')}
fn='adjusted/'+name
_,png=next(render(key,setup(),[json.loads(Path('selection.json').read_text())]))
if '--build' in sys.argv:Path(fn).write_bytes(png)
assert png==Path(fn).read_bytes()
b=old(key);z=assess(key,png)
print(z['face'],z['palette'],z['shift'],z['locks'],z['iou'],z['color'])
assert not z['missing'] and not z['light'] and z['iou']>=b['iou'] and z['lockdiff']<=b['lockdiff'] and z['color']<=b['color']
assert z['palette']<=b['palette']
result=cv.imread(fn)
assert np.array_equal(base[~sel & ((y>144)|(x<130)|(x>210)|(y<57))],result[~sel & ((y>144)|(x<130)|(x>210)|(y<57))])
assert np.all(np.abs(np.array(stats(result))[::3]-np.array(stats(prev))[::3])<.1)
assert np.all(np.array(stats(result))[1::3]<np.array(stats(base))[1::3])
z['src']=fn;picks={key:z}
outlines=[[*key,b['iou'],b['face'],z['face'],z['iou'],b['palette'],z['palette'],'redraw.png',fn]]
with open('brightness.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['版','全毛束L*','黄緑L*','青緑L*','右下L*','右下黄緑L*','右下青緑L*','右下平均絶対差対v7'])
 for version,im in [(7,prev),(8,cv.imread(str(P/'koyomi-component-art-v8/final'/name))),(9,cv.imread(str(P/'koyomi-component-art-v9/corrected'/name))),(10,base),(11,result)]:
  w.writerow([version,*light(im)])
with open('shadows.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['版','領域','画素数','平均L*','平均絶対差対v7','基準より暗い分の全域平均','対v7色相関'])
 for version,im in [(7,prev),(10,base),(11,result)]:
  for j,(label,m) in enumerate(zip(['頭頂部','画面右腕付近','右下','全毛束'],(crown,arm,roi,sel))):
   w.writerow([version,label,int(m.sum()),*stats(im)[j*3:j*3+3],round(float(cv.matchTemplate(im[m][:,None,:],prev[m][:,None,:],cv.TM_CCOEFF_NORMED)[0,0]),5)])
