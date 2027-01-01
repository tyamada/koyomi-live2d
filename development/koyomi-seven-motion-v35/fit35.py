from phys import *
from scipy.sparse import eye,block_diag
from scipy.ndimage import maximum_filter1d
from collections import defaultdict

def lp(A,b,n):
 A=vstack(A).tocsr();b=np.concatenate(b)
 used=np.diff(A.indptr)>0
 assert np.all(b[~used]>-1e-7),b[~used].min()
 A=A[used]
 sol=linprog(np.ones(n*2),hstack([A,-A]),b[used],options={'primal_feasibility_tolerance':1e-9})
 if not sol.success:raise ValueError(sol.message)
 return sol.x[:n]-sol.x[n:]
# Tangent cuts for Euclidean limits on speed, acceleration or horizontal force.
def circle(A,b,O,U,limit,x):
 v=O+np.stack([u@x for u in U],1)
 r=np.linalg.norm(v,axis=1)
 i=np.where(r>limit+1e-9)[0]
 if not len(i):return False
 d=v[i]/r[i,None]
 A.append(sum(u[i].multiply(c[:,None]) for u,c in zip(U,d.T)))
 b.append(np.broadcast_to(limit,r.shape)[i]-(O[i]*d).sum(1))
 return True
def spread(a,j,n):
 return hstack([a if k==j else csr_matrix(a.shape) for k in range(n)]).tocsr()
def wrist(p,keys):
 # Bound the third difference of the adjustment as well as the actual speed and acceleration.
 v=np.diff(p['Rw'],axis=0)
 over=np.linalg.norm(v,axis=1)>2.13009748
 if not over.any():return np.zeros_like(p['Rw'])
 ticks=np.where(maximum_filter1d(np.r_[over,False],101)&np.array([k is not None for k in keys]))[0]
 W=eye(len(keys),format='csr')[:,ticks]
 V=W[1:]-W[:-1];B=V[1:]-V[:-1]
 n=len(ticks)*3
 U=[spread(V,j,3) for j in range(3)]
 D=[spread(B,j,3) for j in range(3)]
 acc=np.diff(v,axis=0)
 A=[];b=[];x=np.zeros(n)
 for j in D:
  h=j[1:]-j[:-1]
  A.extend([h,-h]);b.extend([np.full(h.shape[0],.003)]*2)
 for _ in range(50):
  if not (circle(A,b,v,U,2.13009,x)|circle(A,b,acc,D,np.linalg.norm(acc,axis=1).max()+1e-10,x)):break
  x=lp(A,b,n)
 else:raise ValueError('wrist')
 return W@x.reshape(3,-1).T
def key(m,d,e,g,t):
 f=t-max(0,-d)
 a=[v for v in e if v[0]<f];c=[v for v in g if v[0]<f]
 if a and f-a[-1][0]>=153:
  if f-a[-1][0]<=155:return None
  m=-1;a=a[-1:]
 return (json.dumps([m,d,a,c],separators=(',',':')),int(t))
def prepare(i):
 m,d,e,g,a=json.load(open('raw/%s.json'%i))
 p={k:np.array([x[k] for x in a]) for k in a[0]}
 n=len(a);t=np.arange(n)
 keys=[key(m,d,e,g or [],j) if 1<j<n-2 else None for j in t]
 z,_,f,_=reactions(p,2,np.zeros((n,1)));l,_,u,_=reactions(p,0,np.zeros((n,1)))
 r=wrist(p,keys)
 for k in p:
  if not k.endswith(('k','a')):p[k]+=r*(1 if k=='Rw' else -1.15/73.85)
 active=maximum_filter1d((np.minimum(38-z,z+3)<9.043)|(np.hypot(f,u)>.0129159)|(np.linalg.norm(r,axis=1)>0),181)
 onset=min(x[0] for x in e+(g or []))+max(-d,0)
 if d==0 and not ((np.minimum(38-z,z+3)<9.04256)|(np.hypot(f,u)>.01291596))[:onset].any():active[:onset+1]=False
 return i,p,keys,r,active,l,z,f,u
def solve(group):
 # Simultaneous solve. Histories sharing a prefix have the same displacement variables.
 indices={}
 for i,p,keys,r,active,*_ in group:
  for j in np.where(active)[0]:
   if keys[j]:indices.setdefault(keys[j],len(indices))
 n=len(indices)
 if not n:return []
 A=[];b=[];forces=[];limits=[];effects=[[],[]]
 for i,p,keys,r,active,l,z,f,u in group:
  ticks=[j for j,k in enumerate(keys) if k in indices]
  cols=[indices[keys[j]] for j in ticks]
  W=np.eye(len(keys))[:,ticks]
  cap=min(.012915964,np.hypot(f,u).max())
  margin=max(9.04256009,np.minimum(38-z,z+3).min())
  def expand(a):
   v=csr_matrix(a).tocoo()
   return csr_matrix((v.data,(v.row,np.asarray(cols,dtype=int)[v.col])),shape=(len(keys),n))
  ff=[]
  for j,axis in enumerate([0,2]):
   c,H,h,D=reactions(p,axis,W)
   lo,hi=(l.min(),l.max()) if j==0 else (margin-3,38-margin)
   H=spread(expand(H),j,2)
   A.extend([H,-H]);b.extend([hi-c,c-lo])
   if j==0:
    L=H[1:]-H[:-1];dc=np.diff(c);s=abs(np.diff(l)).max()
    A.extend([L,-L]);b.extend([s-dc,s+dc])
   effects[j].append(spread(expand(D),j,2));ff.append(h)
  forces.append(np.stack(ff,axis=1));limits.extend([cap]*len(keys))
 U=[vstack(y).tocsr() for y in effects]
 O=np.vstack(forces);x=np.zeros(n*2)
 for _ in range(40):
  if not circle(A,b,O,U,np.array(limits),x) and all(min(y)>-1e-9 for y in b[:6*len(group)]):break
  x=lp(A,b,n*2)
  if not circle(A,b,O,U,np.array(limits),x):break
 else:raise ValueError('balance')
 out={}
 for i,p,keys,r,*_ in group:
  for j,k in enumerate(keys):
   if k in indices:
    v=[*r[j],x[indices[k]],x[n+indices[k]]]
    if max(map(abs,v))>1e-12:out[k]=v
 return list(out.items())
groups=defaultdict(list)
for i in range(len(list(Path("raw").glob("*.json")))):
 m,d,*_=json.load(open('raw/%d.json'%i));groups[m,d].append(i)
out=defaultdict(dict)
for ids in groups.values():
 try:
  result=solve([prepare(i) for i in ids])
  for (k,t),v in result:out[k][t]=v
  print(ids,len(result),np.round(np.max(np.abs([v for k,v in result] or [[0]*5]),axis=0),4))
 except Exception as ex:raise RuntimeError(ids) from ex
json.dump(out,open('offset35.json','w'),separators=(',',':'))
