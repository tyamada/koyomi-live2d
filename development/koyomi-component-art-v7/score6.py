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
for path in sorted(Path('.').glob('art*/groups.json')):
 for name,group in json.loads(path.read_text()).items():
  f=path.parent/('out_'+name+'.png')
  if not f.exists():continue
  cache=f.with_suffix('.json')
  if not cache.exists():
   im=cv.imread(str(f));cache.write_text(json.dumps([measure(p+'-'+i,int(a)//45,tile(im,l)) for l,(p,i,a) in enumerate(group)]))
  for l,(q,z) in enumerate(zip(group,json.loads(cache.read_text()))):
   key=tuple(q);p,i,a=q;b=old(key);m=z['mark'];s=check(key,m);z.update(costs(p,i,int(a)//45,z))
   z.update(src=str(f)+'#'+str(l),st=s,light=z['weak'],lost=sum(u!='検出' for u in s.values()),max=max([m[j][-1] for j,u in s.items() if u=='検出'] or [0]))
   need={j for j,r in js[key].items() if r[-1]=='検出'}
   z['missing']=''.join(sorted(j for j in need if s[j]!='検出'))
   opts[key].append(z)
if __name__=='__main__':
 for k in targets:
  z=max(opts[k],key=lambda z:z['iou']-len(z['missing']))
  print(*k,round(z['iou']-float(vs[k][9]),4),z['missing'] or '-',z['lockdiff'],z['wrong'],z['palette'],skirts.get(k,''))
