from fit import *
picks={};outlines=[]
prior={tuple(r[:4]) for r in rows('previous122')}
recover={tuple(r[:4]) for r in rows('target27')}
for p,i,a,s,fac,amt,fn,df,dc in json.loads(Path('selection.json').read_text()):
 k=p,i,a
 z=assess(k,Path(fn).read_bytes());b=old(k)
 assert not z['missing'] and not z['light'] and z['iou']>=b['iou'] and z['lockdiff']<=b['lockdiff'],k
 if p=='skirt':assert z['palette']<=b['palette']
 z['src']=fn;picks[k]=z
 r=vs[k];outlines.append([*k,r[9],r[18],z['iou'],r[10],r[19],z['face'],r[11],r[20],z['color'],s,fn])
assert len(picks)==35
