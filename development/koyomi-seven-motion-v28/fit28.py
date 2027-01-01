import csv,json,numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix,vstack,hstack
from pathlib import Path
ref=[list(csv.DictReader(open(f'summary{v}.csv'))) for v in [25,27]]
groups={}
for file in sorted(Path('dump').glob('*.json')):
 i=int(file.stem)
 a,d,e,p=json.loads(file.read_text())
 g=str(a)+str(e[0][1])
 groups.setdefault(g,[]).append((i,np.array([x[0] for x in e])+max(0,-d),{k:np.array([z[k] for z in p]) for k in p[0]}))
def bound(i,k,high=True):
 return (min if high else max)(float(x[i][k]) for x in ref)
def reactions(p,idx,W):
 # Differentiate the floor moment and horizontal reaction with respect to trunk depth.
 M=[]
 def link(m,a,b=None):
  if not b:b=a
  r=lambda k:0 if k.endswith(('a','k')) or k=='Rw' else 1
  M.append((m,(p[a]+p[b])/2,(r(a)+r(b))/2))
 link(13,'head')
 for s in 'LR':
  for m,a,b in [(15,s+'s',s+'h'),(6,s+'h','belt'),(2.7,s+'s',s+'e'),(2.3,s+'e',s+'w'),(10,s+'h',s+'k'),(5.5,s+'k',s+'a')]:link(m,a,b)
  M.append((2,(p[s+'a']+np.array([(-26.22 if s=='R' else 26.28),532,17.5]))/2,0))
 g=9.81*(532-p['head'][0,1]+41)/1.60
 def dd(x):return np.diff(np.pad(x,((1,1),(0,0)),mode='edge'),2,axis=0)*14400
 total=torque=alpha=beta=F=0
 for m,q,r in M:
  acc=dd(q);f=m*(g-acc[:,1])
  F+=m*acc[:,idx];total+=f;torque+=f*q[:,idx]-m*acc[:,idx]*(532-q[:,1])
  alpha+=r*f;beta+=r*m*(532-q[:,1])
 return torque/total,(alpha[:,None]*W-beta[:,None]*dd(W))/total[:,None],F/total,sum(m*r for m,q,r in M)*dd(W)/total[:,None]


def B(n,t,h):
 u=abs((np.arange(n)[:,None]-t)/h-np.arange(2,160//h-1))
 return (np.maximum(2-u,0)**3-4*np.maximum(1-u,0)**3)/6

def weights(t,d):
 # Smooth partition in gesture age and relative start of weight transfer
 def partition(x,lo,step,count):
  v=np.clip((x-lo)/step,0,count-1)
  a=np.maximum(0,1-np.abs(np.arange(count)-v))
  return a*a*(3-2*a)
 return np.outer(partition(t,100,80,4),partition(d,-120,120,3)).flatten()
def fit(G,h):
 A=[];b=[];width=160//h-3
 for i,t,p in G:
  d=int(ref[1][i]['delay']);w=weights(t[0]-max(0,-d),d)
  n=len(p['Rw'])
  _,_,x,_=reactions(p,0,np.zeros((n,1)))
  z,H,f,D=reactions(p,2,np.hstack([B(n,j,h) for j in t]))
  m=bound(i,'margin',False);cap=np.sqrt(bound(i,'max_friction')**2-x*x)
  for u,v in [(-H,z+3-m),(H,38-m-z),(D,cap-f),(-D,cap+f)]:
   k=np.abs(u).sum(1)>0
   U=csr_matrix(u[k])
   U=hstack([U,csr_matrix((U.shape[0],(5-len(t))*width))])
   A.append(hstack([U*y for y in w]))
   b.append(v[k]-1e-10)
 M=vstack(A);r=linprog(np.ones(2*M.shape[1]),hstack([M,-M]),np.concatenate(b),bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9})
 if not r.success:raise RuntimeError(r.message)
 return (r.x[:M.shape[1]]-r.x[M.shape[1]:]).reshape(4,3,5,width)
out={}
for g,G in groups.items():
 if g=='02':continue  # Both reference limits already met for greeting to bow.
 for h in ([2,4,8] if g=='21' else [8,4,2]):
  try:r=fit(G,h);break
  except RuntimeError:r=None
 if r is None:raise RuntimeError('Cannot fit '+g)
 print(g,h,abs(r).max(),np.count_nonzero(r),flush=True)
 out[g]=[h,[[*map(int,k),r[tuple(k)]] for k in np.argwhere(r!=0)]]
json.dump(out,open('transfer-refit.json','w'))
