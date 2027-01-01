import csv,json,numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix,vstack,hstack
from pathlib import Path
ref=[list(csv.DictReader(open(f'summary{v}.csv'))) for v in [25,28,29,30,31,32]]
groups={}
for file in sorted(Path('dump').glob('*.json')):
 i=int(file.stem)
 a,d,e,p=json.loads(file.read_text())
 g=str(a)+str(e[0][1])
 groups.setdefault(g,[]).append((i,np.array([x[0] for x in e])+max(0,-d),{k:np.array([z[k] for z in p]) for k in p[0]}))
def bound(i,k,high=True):
 return (min if high else max)(float(x[i][k]) for x in ref)
def reactions(p,idx,W,head=False,vertical=False):
 # Differentiate the floor moment and horizontal reaction with respect to trunk depth.
 M=[]
 def link(m,a,b=None):
  if not b:b=a
  r=lambda k:float(k in ('Rh','Lh','belt')) if head else 0 if k.endswith(('a','k')) or k=='Rw' else 1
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
 if vertical:
  mass=sum(m for m,q,r in M)
  return total/(mass*g),-sum(m*r for m,q,r in M)*dd(W)/(mass*g)
 return torque/total,(alpha[:,None]*W-beta[:,None]*dd(W))/total[:,None],F/total,sum(m*r for m,q,r in M)*dd(W)/total[:,None]


def B(n,t,h):
 u=abs((np.arange(n)[:,None]-t)/h-np.arange(2,154//h-1))
 return (np.maximum(2-u,0)**3-4*np.maximum(1-u,0)**3)/6

def spline(t,h,start):
 u=abs((np.arange(156)[:,None]-start)/h-np.arange(2,(154-start)//h-1))
 return (np.maximum(2-u,0)**3-4*np.maximum(1-u,0)**3)/6

def solve(A,b,n):
 M=np.vstack(A);b=np.hstack(b)
 k=np.abs(M).sum(1)>1e-12
 if (~k).any() and min(b[~k])<-1e-8:raise ValueError(('outside',min(b[~k])))
 mat=csr_matrix(M[k])
 r=linprog(np.ones(2*n),hstack([mat,-mat]),b[k],options={'primal_feasibility_tolerance':1e-9})
 if not r.success:raise ValueError('infeasible')
 return r.x[:n]-r.x[n:]
peaks=list(csv.DictReader(open('wrists32.csv')))
def wrist(i,p,t,h):
 # At 120 Hz limit both the speed and the 3D velocity difference.
 W=spline(t,1,44);W[:,:32]=0;W[153]=0
 D=np.diff(W,axis=0)
 v=np.diff(p['Rw'][t:t+156],axis=0)
 cap=min(float(r[i]['max_wrist_step']) for r in ref)
 limit=float(peaks[i]['peak_velocity_change_v32'])
 A=[];b=[];n=W.shape[1]*2;x=np.zeros(n)
 for j in range(60):
  done=True
  for H,d,L,eps in [(D,v,cap,1e-5),(np.diff(D,axis=0),np.diff(v,axis=0),limit,1e-6)]:
   w=d.copy();w[:,:2]+=H@x.reshape(2,-1).T
   m=np.linalg.norm(w,axis=1);k=m>L+1e-9
   if not k.any():continue
   done=False
   u=w[k]/m[k,None]
   A.append(np.hstack([H[k]*u[:,j,None] for j in (0,1)]))
   b.append(L-eps-(u*d[k]).sum(1))
  if done:
   p['Rw'][t:t+156,:2]+=W@x.reshape(2,-1).T
   return x
  x=solve(A,b,n)
 raise ValueError('wrist')
def balance(i,p,t,h):
 W=spline(t,h,44)
 if h==1:W=np.eye(156)[:,45:154]
 # Include the two neighbours when computing second differences.
 T=np.zeros((len(p['Rw']),W.shape[1]));T[t:t+156]=W
 q=slice(t+43,t+156)
 l,H,F,D=[a[q] for a in reactions(p,0,T)]
 l=(l+25.97)/51.94;H/=51.94
 lo=bound(i,'min_left',False);hi=bound(i,'max_left');step=bound(i,'max_load_step')
 cap=bound(i,'max_friction')
 A=[-H,H,np.diff(H,axis=0),-np.diff(H,axis=0),D,-D]
 b=[l-lo,hi-l,step-np.diff(l),step+np.diff(l),cap-F,cap+F]
 r=solve(A,[y-1e-10 for y in b],W.shape[1])
 z,Z,f,R=[a[q] for a in reactions(p,2,T)]
 m=bound(i,'margin',False)
 limit=np.sqrt(np.maximum(0,cap**2-(F+D@r)**2))
 try:
  s=solve([-Z,Z,R,-R],[z+3-m-1e-10,38-m-z-1e-10,limit-f-1e-10,limit+f-1e-10],W.shape[1])
 except ValueError:
  if h>1:raise
  _,H2,_,D2=[a[q] for a in reactions(p,2,T,True)]
  Z=np.hstack((Z,H2));R=np.hstack((R,D2))
  s=solve([-Z,Z,R,-R],[z+3-m-1e-10,38-m-z-1e-10,limit-f-1e-10,limit+f-1e-10],Z.shape[1])
 return r,s
def lift(i,p,t):
 W=spline(t,1,44)
 T=np.zeros((len(p['Rw']),W.shape[1]));T[t:t+156]=W
 y,H=reactions(p,0,T,vertical=True)
 floor=max(float(r[i]['min_vertical']) for r in ref[-1:])
 if y.min()>=floor-1e-9:return []
 # Limit downward acceleration across the whole transition.
 y0=H.shape[1]
 d=solve([-H],[y-floor-1e-10],y0)
 for key in p:
  if key not in ('Rw','Rk','Lk','Ra','La'):p[key][:,1]+=T@d
 print('lift',i,y.min(),floor,abs(d).max())
 return d.tolist()
out={}
for g,G in groups.items():
 for i,t,p in G:
  try:
   stage='arm';x=wrist(i,p,t[-1],4)
   stage='vertical';v=lift(i,p,t[-1])
   for h in [4,2,1]:
    try:
     stage='balance';a,b=balance(i,p,t[-1],h);break
    except ValueError:
     if h==1:raise
   print(i,h,*[round(abs(k).max(),4) for k in (x,a,b)])
   out[str(i)]=[h,x.tolist(),a.tolist(),b.tolist(),v]
  except ValueError as err:print('FAIL',i,stage,err,flush=True)
assert len(out)==42
# Interpolate by arm pair, number of commands, first phase and transfer delay.
profiles={}
for name,G in groups.items():
 for i,t,p in G:
  delay=int(ref[1][i]['delay'])
  phase=int(t[0])-max(0,-delay)
  profiles.setdefault(name+'-'+str(len(t)),[]).append([phase,delay,*out[str(i)]])
json.dump(profiles,open('arcs33-refit.json','w'),separators=(',',':'))
