from pathlib import Path
import csv,json,math,numpy as np
root=Path(__file__).parent
data=json.loads((root/'skeleton.json').read_text())
assert data==json.loads((root/'data.js').read_text()[12:-2])
P=data['poses']
assert len(P)==17 and len(data['edges'])==27
err=[];diff=[];worst=[];joints=list(csv.DictReader((root/'joints.csv').open()))
assert len(joints)==2040
for p in P:
 a=p['positions']
 assert len(a)==28 and len(p['errors'])==8
 for n,(par,v) in data['edges'].items():
  diff.append(abs(math.dist(a[n],a[par])-v))
  z=n
  for _ in range(28):
   if z=='C':break
   z=data['edges'][z][0]
  assert z=='C'
 for k,(o,m) in enumerate(zip(p['offsets'],p['measured'])):
  t=k*np.pi/4;dist=[]
  for n,(x,y,z) in a.items():
   q=[o[0]+p['scale']*(math.cos(t)*x-math.sin(t)*z),o[1]-p['scale']*y]
   if n in m:dist.append(math.dist(m[n],q))
  assert np.allclose([len(dist),np.median(dist),np.percentile(dist,95),max(dist)],p['errors'][k],atol=2e-6)
  err.extend(dist);worst.append((max(dist),p['id'],k*45))
assert max(diff)<.000003 and len(err)==1677
print(len(diff),max(diff),len(err),np.percentile(err,[50,95,100]),sum(x>15 for x in err),sum(x>25 for x in err),len([v for v in worst if v[0]>25]))
print(sorted(worst,reverse=True)[:8])
