from mixed import *
import mesh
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
m=mesh.data['thanks']
pairs=np.array([(i,j) for i,j in combinations(range(36),2) if ':'.join(sorted([m['parts'][i],m['parts'][j]])) not in m['seams']])
def audit(num):
 data=json.load(open('finalposes/%d.json'%num));x=np.asarray(data['samples']).reshape(-1,36,7)
 assert np.max(np.ptp(x[:,[11,12,25,26]],axis=0))==0
 out=[]
 vs=[key(q) for q in x[::4]]
 for i,(a,b) in enumerate(zip(vs,vs[1:])):
  r=scanpair((a,b));chunk=x[i*4:i*4+5]
  l,d=bound(chunk[:-1,pairs].reshape(-1,2,7),chunk[1:,pairs].reshape(-1,2,7))
  if any(r):print(num,i,r,flush=True)
  out.append([num,i,l,d,r[0],len(r[1]),r[2]])
 with open('verified27/%d.csv'%num,'w') as f:csv.writer(f,lineterminator='\n').writerows(out)
 print(num,np.sum(np.array(out)[:,4:],axis=0),flush=True)
for num in sys.argv[1:]:audit(int(num))
