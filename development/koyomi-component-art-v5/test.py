from base import *
from mixed import measure
from select_views import costs
def check(key,m):
 out={}
 for j,r in js[key].items():
  if j not in m:out[j]='未検出';continue
  x,y,c,_,d=m[j]
  other=min(math.dist((x,y),list(map(float,q[4:6]))) for n,q in js[key].items() if n!=j)
  out[j]='検出' if d<=10 else '対応保留' if other<d*.62 or c<145 else '位置要確認'
 return out
def old(key):
 r=vs[key];z=dict(zip('max lost light iou face color locks lockdiff palette'.split(),map(float,r[15:])))
 z.update(src=r[4],mark={j:list(map(float,v[12:17])) for j,v in js[key].items() if v[12]},st={j:v[-1] for j,v in js[key].items()});return z
opts=defaultdict(list)
for path in sorted(Path('.').glob('draw*/groups.json')):
 for name,group in json.loads(path.read_text()).items():
  f=path.parent/('out_'+name+'.png')
  if not f.exists():continue
  cache=f.with_suffix('.json')
  if not cache.exists():
   im=cv.imread(str(f));cache.write_text(json.dumps([measure(p+'-'+i,int(a)//45,tile(im,l)) for l,(p,i,a) in enumerate(group)]))
  for l,(q,z) in enumerate(zip(group,json.loads(cache.read_text()))):
   key=tuple(q);p,i,a=q;b=old(key);m=z['mark'];s=check(key,m);z.update(costs(p,i,int(a)//45,z))
   z.update(src=str(f)+'#'+str(l),st=s,light=z['weak'],lost=sum(u!='検出' for u in s.values()),max=max([m[j][-1] for j,u in s.items() if u=='検出'] or [0]))
   need={j for j,r in js[key].items() if r[-1]=='検出'}|set(lost[key]);z['missing']=''.join(sorted(j for j in need if s[j]!='検出'))
   z['ok']=not z['missing'] and '位置要確認' not in s.values() and z['lockdiff']<=max(1,b['lockdiff']) and z['palette']<=max(.4,b['palette']) and z['edge']<.015 and z['iou']>=b['iou']-.04 and z['face']>=b['face']-.14 and z['wrong']<=int(key==('back','02','135'))
   z['cost']=z['palette']*(100 if p=='skirt' else 4)+2*z['light']+z['lost']+z['max']*.15-6*z['iou']-3*z['face']+z['lockdiff']
   opts[key].append(z)
picks={};todo=[]
for key in targets:
 b=old(key);r=vs[key];good=[z for z in opts[key] if z['ok']]
 z=min(good,key=lambda z:z['cost']) if good else b
 if key in skirts and z['palette']>=b['palette'] and not lost[key]:z=b
 picks[key]=z
 if z==b or key in skirts and z['palette']>float(r[14]):todo.append(key)
# Reviewed alternatives with separated joint marks; indices in reading order from zero.
for tag,n,l in [('back-02-135',2,2),('back-13-270',6,2),('cardigan-03-45',5,7),('cardigan-17-225',9,2),('cardigan-13-45',6,2),('skirt-03-0',1,0),('skirt-03-180',8,0),('skirt-03-270',3,2),('skirt-09-90',6,6),('skirt-10-315',6,7),('skirt-10-45',11,5),('skirt-13-180',8,3),('skirt-14-315',6,2),('skirt-15-180',8,4),('skirt-17-135',8,5),('skirt-17-180',8,6),('skirt-17-225',11,3)]:
 k=tuple(tag.split('-'))
 picks[k]=next(z for z in opts[k] if z['src'].startswith(f'draw{n}/') and z['src'].endswith('#'+str(l)) and z['ok'])
