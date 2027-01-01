from pathlib import Path
from stance import correct,amplitude
import csv,sys,json,ctypes as ct,numpy as np
from fixed import make,labels
import mesh as geo
neutral=json.loads(Path('neutral44.json').read_text())

# The forearm crosses the former depth pole during a wave.
# Keep the same angular origin on every ring throughout the movement.
def stable_tube(a,b,knots,n=14):
 u=geo.norm(b-a)
 axis=geo.X if len(knots)==6 and n==14 else (geo.Z if abs(u[2])<.91 else geo.X)
 s=geo.norm(geo.cross3(u,axis))
 z=geo.cross3(s,u)
 return geo.loft([(geo.mix(a,b,t),(r,r*d)) for t,r,d in knots],n,s,z)
geo.tube=stable_tube

idle,t,sizes=make(neutral['row'])
t=t.astype(np.int32)
scan=ct.CDLL('./sweep42.dylib').scan
scan.argtypes=[ct.c_void_p]*6+[ct.c_int]+[ct.c_void_p]*2
owner=np.repeat(np.arange(len(labels),dtype='i'),list(map(int,sizes)))
part=owner[t[:,0]].copy()
skip=np.zeros((32,32),'i')
def test(a,b,tri=t,ids=part,left=None,right=None):
 c=np.zeros_like(skip);proof=c.copy()
 if left is None:left,right=a,b
 bad=scan(a.ctypes.data,b.ctypes.data,left.ctypes.data,right.ctypes.data,tri.ctypes.data,ids.ctypes.data,len(tri),c.ctypes.data,proof.ctypes.data)
 return bad,c,proof

links=['head-nose','head-neck','head-earR','head-earL','neck-trunk']
for s in 'RL':
 links+=['trunk-leg'+s,'leg'+s+'-foot'+s,'trunk-upper'+s,'upper'+s+'-fore'+s,'fore'+s+'-palm'+s]
 links+=['palm'+s+'-'+d+s for d in ['index','middle','ring','little','thumb']]
allowed=np.zeros_like(skip,dtype=bool)
for link in links:
 l,r=link.split('-');allowed[labels.index(l),labels.index(r)]=True
# Two separated endpoint triangles cross strictly between endpoints.
a=np.array([[0,0,0],[2,0,0],[0,2,0],[.2,.2,-1],[.9,.2,-1],[.2,.9,-1]],float)
b=a.copy();b[3:,2]=2
for x,y,hit in [(a,a,0),(b,b,0),(a,b,1)]:
 assert test(x,y,np.arange(6,dtype='i').reshape(2,3),np.array([0,1],'i'))[1][0,1]==hit
edges=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
assert len(set(map(tuple,edges)))==len(edges) and set(map(tuple,edges))==set(map(tuple,edges[:,::-1]))
assert np.all(owner[t]==part[:,None])
sole=idle[:,1]==532
assert sole.sum()==4

def key(row):
 x=np.reshape(row,(-1,7))
 v,u,s=make(row)
 # Ease the chin upward when head and torso converge during a bow.
 h=x[0,:3]*.5+x[0,3:6]*.5
 # Give the tip a small projection while retaining the original base.
 normal=x[1,3:6]-h
 normal/=np.linalg.norm(normal)
 root=owner==1
 v[root]+=np.clip(1+(v[root]-x[1,3:6])@normal/3.4,0,1)[:,None]*normal*.85
 chest=x[4,:3]
 d=np.linalg.norm(chest-h)
 w=np.clip((85-d)/3.5,0,1)
 w=w*w*(3-2*w)
 v[owner==0,1]-=w*2.5*np.clip((v[owner==0,1]-h[1]-12)/20,0,1)**2
 assert np.array_equal(t,u) and np.array_equal(v[sole],idle[sole])
 return v,correct(v,amplitude(x))
def scanpair(ab):
 (a,c),(b,d)=ab
 bad,h,p=test(a,b,left=c,right=d)
 return (bad,[(labels[i],labels[j]) for i,j in zip(*(h*~allowed).nonzero())],int((1-p[allowed]).sum()))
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
m=neutral

pairs=np.array([(i,j) for i,j in combinations(range(36),2) if ':'.join(sorted([m['parts'][i],m['parts'][j]])) not in m['seams']])
def audit(num):
 data=json.load(open('final44/%d.json'%num));x=np.asarray(data['samples']).reshape(-1,36,7)
 assert np.max(np.ptp(x[:,[11,12,25,26]],axis=0))==0
 out=[]
 vs=[key(q) for q in x[::4]]
 for i,(a,b) in enumerate(zip(vs,vs[1:])):
  r=scanpair((a,b));chunk=x[i*4:i*4+5]
  l,d=bound(chunk[:-1,pairs].reshape(-1,2,7),chunk[1:,pairs].reshape(-1,2,7))
  if any(r):print(num,i,r,flush=True)
  out.append([num,i,l,d,r[0],len(r[1]),r[2]])
 with open('checked/%d.csv'%num,'w') as f:csv.writer(f,lineterminator='\n').writerows(out)
 print(num,np.sum(np.array(out)[:,4:],axis=0),flush=True)
