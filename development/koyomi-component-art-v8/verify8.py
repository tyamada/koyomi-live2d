from design import *
picks={};outlines=[]
prior={tuple(r[:4]) for r in rows('previous122')}
recover={tuple(r[:4]) for r in rows('target27')}
for name,param in json.loads(Path('selection.json').read_text()).items():
 k=tuple(name.split('-'));b=old(k);r=vs[k];fn='final/'+name+'.png'
 buf,_,_=setup(k)
 _,png=next(render(k,buf,[param]))
 if '--build' in sys.argv:Path(fn).write_bytes(png)
 assert png==Path(fn).read_bytes()
 z=assess(k,png)
 print(name,goal.get(k,b['face']),z['face'],b['palette'],z['palette'],z['shift'],z['lockdiff'])
 assert not z['missing'] and not z['light'] and z['iou']>=b['iou'] and z['lockdiff']<=b['lockdiff'] and z['color']<=b['color'],k
 assert z['face']>=goal.get(k,b['face']),k
 if k[0]=='skirt':assert z['palette']<=b['palette']
 z['src']=fn;picks[k]=z
 outlines.append([*k,goal.get(k,''),b['face'],z['face'],r[14],b['palette'],z['palette'],opts[k][0]['src'],fn])
assert set(picks)==set(targets)
