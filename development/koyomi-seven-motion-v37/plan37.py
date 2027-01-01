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
 i=np.where(r>limit+3e-9)[0]
 if len(i):
  # Exclude immutable history only within floating point roundoff.
  free=sum(np.diff(u.indptr)[i] for u in U)>0
  assert np.all((r-np.broadcast_to(limit,r.shape))[i[~free]]<1e-8)
  i=i[free]
 if not len(i):return False
 d=v[i]/r[i,None]
 A.append(sum(u[i].multiply(c[:,None]) for u,c in zip(U,d.T)))
 b.append(np.broadcast_to(limit,r.shape)[i]-(O[i]*d).sum(1))
 return True
def spread(a,j,n):
 return hstack([a if k==j else csr_matrix(a.shape) for k in range(n)]).tocsr()
def wrist(p,keys,acc_limit):
 # Bound the third difference of the adjustment as well as the actual speed and acceleration.
 v=np.diff(p['Rw'],axis=0)
 over=(np.linalg.norm(v,axis=1)>2.13009749)|np.r_[False,np.linalg.norm(np.diff(v,axis=0),axis=1)>acc_limit+4e-9]
 if not over.any():return np.zeros_like(p['Rw'])
 ticks=np.where(maximum_filter1d(np.r_[over,False],101)&np.array([k is not None for k in keys]))[0]
 W=eye(len(keys),format='csr')[:,ticks]
 V=W[1:]-W[:-1];B=V[1:]-V[:-1]
 n=len(ticks)*3
 U=[spread(V,j,3) for j in range(3)]
 D=[spread(B,j,3) for j in range(3)]
 # Leave a numerical guard on movable samples only.
 acc_limit=acc_limit-1e-7*(np.diff(B.indptr)>0)
 acc=np.diff(v,axis=0)
 A=[];b=[];x=np.zeros(n)
 for j in D:
  h=j[1:]-j[:-1]
  h=h[np.diff(h.indptr)==4]
  A.extend([h,-h]);b.extend([np.full(h.shape[0],.003)]*2)
 for _ in range(50):
  if not (circle(A,b,v,U,2.1300899,x)|circle(A,b,acc,D,acc_limit,x)):break
  x=lp(A,b,n)
 else:raise ValueError('wrist')
 return W@x.reshape(3,-1).T
def solve(group,step_limit,bounds,extra=False):
 # Simultaneous solve. Histories sharing a prefix have the same displacement variables.
 indices={}
 for i,p,keys,r,active,*_ in group:
  for j in np.where(active)[0]:
   if keys[j]:indices.setdefault(keys[j],len(indices))
 n=len(indices)
 if not n:return []
 width=3 if extra else 2
 A=[];b=[];forces=[];limits=[];effects=[[],[]]
 for i,p,keys,r,active,l,z,f,u in group:
  ticks=[j for j,k in enumerate(keys) if k in indices]
  cols=[indices[keys[j]] for j in ticks]
  W=np.eye(len(keys))[:,ticks]
  cap=.012915955
  left,right,margin=bounds
  def expand(a):
   v=csr_matrix(a).tocoo()
   return csr_matrix((v.data,(v.row,np.asarray(cols,dtype=int)[v.col])),shape=(len(keys),n))
  ff=[]
  for j,axis in enumerate([0,2]):
   c,H,h,D=reactions(p,axis,W)
   lo,hi=(left,right) if j==0 else (margin-3,38-margin)
   H=spread(expand(H),j,width)
   D=spread(expand(D),j,width)
   if extra and j==1:
    _,J,_,K=reactions(p,axis,W,True)
    H+=spread(expand(J),2,width)
    D+=spread(expand(K),2,width)
    B=spread(expand(W),2,width)
    for mat,cap2 in [(B,4),(B[1:]-B[:-1],.3),(B[2:]-2*B[1:-1]+B[:-2],.075)]:
     A.extend([mat,-mat]);b.extend([np.full(mat.shape[0],cap2)]*2)
   A.extend([H,-H]);b.extend([hi-c,c-lo])
   if j==0:
    L=H[1:]-H[:-1];dc=np.diff(c);s=step_limit
    A.extend([L,-L]);b.extend([s-dc,s+dc])
   effects[j].append(D);ff.append(h)
  forces.append(np.stack(ff,axis=1));limits.extend([cap]*len(keys))
 U=[vstack(y).tocsr() for y in effects]
 O=np.vstack(forces);x=np.zeros(n*width)
 for _ in range(40):
  circle(A,b,O,U,np.array(limits),x)
  x=lp(A,b,n*width)
  if not circle(A,b,O,U,np.array(limits),x):break
 else:raise ValueError('balance')
 out={}
 for i,p,keys,r,*_ in group:
  for j,k in enumerate(keys):
   if k in indices:
    v=[*r[j],x[indices[k]],x[n+indices[k]],x[2*n+indices[k]] if extra else 0]
    if max(map(abs,v))>1e-12:out[k]=v
 return list(out.items())
def plan(forecasts,history=None):
 last=np.zeros((0,6))
 import plan36
 reference=[]
 plan36.plan(forecasts,reference)
 for (cut,arm,a),baseline in zip(forecasts,reference):
  n=len(a)
  p={k:np.array([x[k] for x in a]) for k in a[0]}
  # Preserve peaks of the uncorrected forecast. Keep a small allowance
  # for distributing corrections across adjacent updates.
  raw_x=reactions(p,0,np.zeros((n,1)))[0]
  step_limit=np.minimum(.4634,np.maximum(.225,abs(np.diff(raw_x))))
  step_limit[:max(0,cut-1)]=.4634
  acc_limit=np.minimum(.1436818,np.maximum(.055,np.linalg.norm(np.diff(p['Rw'],2,axis=0),axis=1)))
  ref={k:v.copy() for k,v in p.items()}
  for j,v in baseline.items():
   for k in ref:
    if k.endswith(('k','a')):continue
    ref[k][j]+=np.array(v[:3])*(1 if k=='Rw' else -1.15/73.85)
    if k!='Rw':ref[k][j,::2]+=v[3:5]
    if k in ("Rh","Lh","belt"):ref[k][j,2]+=v[5]
  xx=reactions(ref,0,np.zeros((n,1)))[0]
  zz=reactions(ref,2,np.zeros((n,1)))[0]
  bounds=xx.min()-1e-9,xx.max()+1e-9,np.minimum(38-zz,zz+3).min()-1e-10
  cur=np.zeros((n,6))
  c=min(len(last),cut+1)
  cur[:c]=last[:c]
  for k in p:
   if not k.endswith(('k','a')):
    p[k]+=cur[:,:3]*(1 if k=='Rw' else -1.15/73.85)
    if k!='Rw':p[k][:,::2]+=cur[:,3:5]
    if k in ("Rh","Lh","belt"):p[k][:,2]+=cur[:,5]
  if arm is None:
   # Reserve depth for a new request during a deep bow.
   reserve=-3*np.clip((15-p["belt"][:,2])/15,0,1)**2
   phase=np.clip((np.arange(n)-cut)/80,0,1)
   reserve*=phase**2*(3-2*phase)
   cur[:,4]+=reserve
   for k in p:
    if not k.endswith(("k","a")) and k!="Rw":p[k][:,2]+=reserve
  keys=[j if cut<j<n-2 and (arm is None or not 153<=j-arm<=155) else None for j in range(n)]
  r=wrist(p,keys,acc_limit)
  cur[:,:3]+=r
  for k in p:
   if not k.endswith(('k','a')):p[k]+=r*(1 if k=='Rw' else -1.15/73.85)
  z,_,f,_=reactions(p,2,np.zeros((n,1)));l,_,u,_=reactions(p,0,np.zeros((n,1)))
  lo,hi,margin=bounds
  # Frozen history and the canonical end segment cannot be changed.
  editable=maximum_filter1d(np.array([k is not None for k in keys]),3)
  bounds=(np.where(editable,lo,np.minimum(lo,l)),np.where(editable,hi,np.maximum(hi,l)),np.where(editable,margin,np.minimum(margin,np.minimum(38-z,z+3))))
  active=maximum_filter1d((l<lo)|(l>hi)|np.r_[False,abs(np.diff(l))>step_limit+1e-8]|(np.minimum(38-z,z+3)<margin)|(np.hypot(f,u)>.012915966),201)
  if active.any():
   data=[(0,p,keys,r,active,l,z,f,u)]
   try:solution=solve(data,step_limit,bounds)
   except ValueError:
    relaxed=step_limit.copy()
    relaxed[max(0,cut-1):]=step_limit[max(0,cut-1):].max()
    solution=solve(data,relaxed,bounds,True)
   for j,v in solution:cur[j,3:]+=v[3:]
  if history is not None:history.append({j:v.tolist() for j,v in enumerate(cur) if np.any(v)})
  last=cur
 return {j:v.tolist() for j,v in enumerate(last) if np.any(v)}
if __name__=='__main__':
 import sys
 if len(sys.argv)==1:json.dump(plan(json.load(sys.stdin)),sys.stdout)
 for i in sys.argv[1:]:
  try:
   history=[]
   x=plan(json.load(open('forecast/'+i+'.json')),history)
   json.dump(history,open('solutions/h'+i+'.json','w'))
   json.dump(x,open('solutions/'+i+'.json','w'));print(i,len(x),flush=True)
  except Exception as ex:
   import traceback
   print(i,'FAIL',[(t.name,t.lineno) for t in traceback.extract_tb(ex.__traceback__)],ex,flush=True)
