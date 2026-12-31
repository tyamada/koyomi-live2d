from pick import *
picks={};outlines=[]
for p,i,a,s,meta,fn in json.loads(Path('selection.json').read_text()):
 k=(p,i,a)
 z=assess(k,Path(fn).read_bytes())
 assert criteria(k,z)=='OK',(k,criteria(k,z))
 if p=='skirt':assert z['palette']<=limit(k),(k,z['palette'],limit(k))
 z['src']=fn
 picks[k]=z
 r=vs[k];outlines.append([*k,r[9],r[18],z['iou'],round(z['iou']-float(r[9]),5),s,fn])
assert len(picks)==35 and all(float(r[5])>float(r[3]) for r in outlines)
prior={tuple(r[:4]) for r in rows('previous122')}
recover={tuple(r[:4]) for r in rows('target27')}
