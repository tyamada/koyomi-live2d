from design import *
prior={tuple(r[:4]) for r in rows('previous122')}
recover={tuple(r[:4]) for r in rows('target27')}
fn='retouched/'+name
_,png=next(render(key,setup(),[json.loads(Path('selection.json').read_text())]))
if '--build' in sys.argv:Path(fn).write_bytes(png)
assert png==Path(fn).read_bytes()
b=old(key);z=assess(key,png)
print(z['face'],z['palette'],z['shift'],z['locks'],z['iou'],z['color'])
assert not z['missing'] and not z['light'] and z['iou']>=b['iou'] and z['lockdiff']<=b['lockdiff'] and z['color']<=b['color']
assert z['face']>=b['face'] and z['palette']<=b['palette']
z['src']=fn;picks={key:z}
outlines=[[*key,b['iou'],b['face'],z['face'],z['iou'],b['palette'],z['palette'],'redraw.png',fn]]
with open('brightness.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['版','全毛束L*','黄緑L*','青緑L*','右下L*','右下黄緑L*','右下青緑L*','右下平均絶対差対v7'])
 for version,im in [(7,prev),(8,cv.imread(str(P/'koyomi-component-art-v8/final'/name))),(9,base),(10,cv.imread(fn))]:
  w.writerow([version,*light(im)])
