from design import *
picks={};outlines=[]
prior={tuple(r[:4]) for r in rows('previous122')}
recover={tuple(r[:4]) for r in rows('target27')}
for name,(idx,param) in json.loads(Path('selection.json').read_text()).items():
 k=tuple(name.split('-'));b=old(k);r=vs[k];fn='corrected/'+name+'.png'
 buf,_,_=setup(k,idx)
 _,png=next(render(k,buf,[param]))
 if '--build' in sys.argv:Path(fn).write_bytes(png)
 assert png==Path(fn).read_bytes()
 z=assess(k,png)
 print(name,goal.get(k,b['face']),z['face'],b['palette'],z['palette'],z['shift'],z['lockdiff'])
 assert not z['missing'] and not z['light'] and z['iou']>=b['iou'] and z['lockdiff']<=b['lockdiff'] and z['color']<=b['color'],k
 assert z['face']>=b['face'] and z['palette']<=goal.get(k,b['palette']),k
 if k[0]=='skirt':assert z['palette']<=b['palette']
 z['src']=fn;picks[k]=z
 outlines.append([*k,b['iou'],b['face'],z['face'],goal.get(k,''),b['palette'],z['palette'],opts[k][idx]['src'],fn])
assert set(picks)==set(targets)

with open('brightness.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['版','全毛束L*','黄緑L*','青緑L*'])
 for v,path in [(7,P/'koyomi-component-art-v7/revised'),(8,B/'final'),(9,Path('corrected'))]:
  w.writerow([v,*light(cv.imread(str(path/'back-02-135.png')))])
