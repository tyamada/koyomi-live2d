"""Independent distance verification of the exported poses in volumes.json."""
from pathlib import Path
import json,numpy as np,csv
from itertools import combinations
def dot(a,b):
 return (a*b).sum(axis=-1)
def seg(a,b,c,d):
 u,v,w=b-a,d-c,a-c
 A,B,C,D,E=dot(u,u),dot(u,v),dot(v,v),dot(u,w),dot(v,w)
 den=A*C-B*B
 t=(B*E-C*D)/np.maximum(den,1e-12)
 s=(A*E-B*D)/np.maximum(den,1e-12)
 def sq(t,s):
  x=w+t[...,None]*u-s[...,None]*v
  return dot(x,x)
 low=np.where((den>1e-10)&(t>=0)&(t<=1)&(s>=0)&(s<=1),sq(t,s),np.inf)
 for end in (np.zeros_like(t),np.ones_like(t)):
  low=np.minimum(low,sq(end,np.clip((E+end*B)/C,0,1)))
  low=np.minimum(low,sq(np.clip((end*B-D)/A,0,1),end))
 return np.sqrt(low)
root=Path('../koyomi-seven-motion-v14')
for file in [*Path('motions').glob('*.json'),*map(Path,['volumes.json','contact.csv','figure.js','load.csv','checks.csv','surfaces.csv','pairs.csv','seven.mp4'])]:
 assert file.read_bytes()==(root/file).read_bytes(),file
total=0
for name,m in json.loads(Path('volumes.json').read_text()).items():
 names=m['parts'];coords=np.array(m['samples']).reshape(-1,len(names),7)
 assert m['hz']==120 and len(names)==36 and np.isfinite(coords).all()
 ix=[(j,k) for j,k in combinations(range(len(names)),2) if ':'.join(sorted([names[j],names[k]])) not in m['seams']]
 assert len(ix)==586
 j,k=np.array(ix).T
 low=np.inf
 for chunk in np.array_split(coords,12):
  a,b=chunk[:,j],chunk[:,k]
  gaps=seg(a[:,:,:3],a[:,:,3:6],b[:,:,:3],b[:,:,3:6])-a[:,:,6]-b[:,:,6]
  low=min(low,gaps.min())
 assert low>.4
 total+=len(coords)
 print(name,len(coords),round(low,6))
assert total==3807
def bound(x,y,depth=0):
 mid=(x+y)/2
 a,b=mid[:,0],mid[:,1]
 gap=seg(a[:,:3],a[:,3:6],b[:,:3],b[:,3:6])-a[:,6]-b[:,6]
 delta=(y-x)*.5
 velocities=delta[:,:,:6].reshape(-1,2,2,3)
 speed=np.linalg.norm(velocities[:,0,:,None,:]-velocities[:,1,None,:,:],axis=-1).max((1,2))+np.abs(delta[:,:,6].sum(1))
 margin=gap-speed
 refine=margin<=.4
 if not refine.any():return margin.min(),depth
 assert depth<16 and gap.min()>.4
 l,d=bound(x[refine],mid[refine],depth+1)
 r,e=bound(mid[refine],y[refine],depth+1)
 return min(l,r,margin[~refine].min(initial=np.inf)),max(d,e)
with open('physical.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['motion','start_120Hz','pairs','gap_lower_bound','max_depth'])
 for name,m in json.loads(Path('volumes.json').read_text()).items():
  x=np.array(m['samples']).reshape(-1,36,7)
  pairs=np.array([(i,j) for i,j in combinations(range(36),2) if ':'.join(sorted([m['parts'][i],m['parts'][j]])) not in m['seams']])
  for k in range(len(x)-1):
   low,d=bound(x[k][pairs],x[k+1][pairs]);w.writerow([name,k,len(pairs),low,d])
