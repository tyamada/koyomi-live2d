"""New fixed-length pose solver. Inputs: v2 image observations only; no prior bone or rig files."""
from pathlib import Path
import numpy as np, csv,json
from scipy.optimize import least_squares
root=Path(__file__).resolve().parent
art=root.parent/'koyomi-base-motion-art-v2'
base=root.parent/'koyomi-base-motion-skeleton-v1'
def read(path):
 with path.open() as f:return list(csv.DictReader(f))
def write(name,head,data):
 with (root/name).open('w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(head.split());w.writerows(data)
obs={}
old={}
for r in read(base/'joints.csv'):
 if r['x']=='':continue
 i,k,n=int(r['pose']),int(r['deg'])//45,r['joint']
 if (i,k)==(6,7) and n in 'Aa':n=n.swapcase()
 obs[i,k,n]=np.array([float(r['x']),float(r['y'])])
 old[i,k,n]=(r['joint'],r['source'],float(r['error_px']))
# Same physical dots followed through the ankle relabelling.
def measure(pair):
 u,v=pair
 return np.median([np.linalg.norm(obs[i,k,u]-obs[i,k,v]) for i in (12,13,14,15) for k in (0,4) if (i,k,u) in obs and (i,k,v) in obs])
def bilateral(pair):return np.mean([measure(pair),measure(pair.lower())])
hip=np.hypot(measure('Hh')/2,15)
# Chest at the shoulder midpoint, independent collar surface landmark.
nodes='CJNOSsHhEeKkWwAa'
parent='CJNJJCCSsHhEeKk'
lengths=np.array([measure('NC')-11,14,max(np.linalg.norm(obs[i,0,'N']-obs[i,0,'O']) for i in (12,13,14,15)),*[np.hypot(measure('Ss')/2,9)]*2,*[hip]*2,*[bilateral(x) for x in ['SE','HK','EW','KA'] for _ in (1,2)]])
print(lengths)
ix=nodes.index;par=np.array(list(map(ix,parent)))
chain=np.zeros((len(nodes),len(parent)))
for j,p in enumerate(par):chain[j+1]=chain[p];chain[j+1,j]=1
ang=np.arange(8)*np.pi/4
P=np.array([[[np.cos(t),0,-np.sin(t)],[0,-1,0]] for t in ang])
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def norm(a):return np.linalg.norm(a,axis=-1)
def project(a,s,b):return s[:,None,None]*(a@P.transpose(0,2,1))+b[:,None,:]
def solve(i):
 target=np.array([[obs.get((i,k,n),[np.nan]*2) for n in nodes] for k in range(8)])
 k,j=np.where(np.isfinite(target[:,:,0]));t=target[k,j]
 # Scale from multiple long, nearly frontal segments
 spans=[]
 for b,c in [('S','E'),('s','e'),('K','A'),('k','a'),('E','W'),('e','w'),('H','K'),('h','k')]:
  d=norm(target[:,ix(b)]-target[:,ix(c)])/lengths[ix(c)-1]
  if np.isfinite(d).any():spans.append(np.nanpercentile(d,85))
 scale=np.clip(np.median(spans),.80,1.26)
 # Solve a free multiview reconstruction with unknown per-view translations.
 mat=np.zeros((len(k)*2,61))
 for r,(u,v) in enumerate(zip(k,j)):
  mat[2*r:2*r+2,45+u*2:47+u*2]=np.eye(2)
  if v:mat[2*r:2*r+2,3*v-3:3*v]=scale*P[u]
 init=np.linalg.lstsq(mat,t.ravel(),rcond=None)[0]
 a=np.r_[[[0.,0.,0.]],init[:45].reshape(-1,3)]
 a[1]=(a[4]+a[5])/2
 a[1]=a[1]*.75+a[2]*.225
 v0=unit(a[1:]-a[par])
 def parse(x):
  v=x[:45].reshape(-1,3);a=chain@(lengths[:,None]*unit(v))
  return a,x[45:61].reshape(8,2),scale*np.exp(x[61:]),v
 def core(x):
  a,b,s,v=parse(x)
  return np.r_[(project(a,s,b)[k,j]-t).ravel(),(norm(v)-1)*20,(s-scale)*100,(a[4]+a[5]-2*a[1])*.6,(a[4]-a[5]+[76,0,0])*.65,(a[6]-a[7]+[80,0,0])*.75,(a[6]+a[7]+[0,30,0])*.5]
 x=least_squares(core,np.r_[v0.ravel(),init[45:],np.zeros(8)],loss='soft_l1',f_scale=6,max_nfev=60).x
 ref,b,s,v=parse(x);v=unit(v)
 scale0=s.copy();original=b.copy();coarse=project(ref,s,b)
 # Fit angular keys and page placement with a shared origin and exact lengths.
 # Independent initialization and iterative periodic neighbour updates.
 def single(u,prev,other):
  valid=np.isfinite(target[u,:,0])
  start=b[u].copy()
  def f(x):
   w=x[:-2].reshape(-1,3);a=chain@(lengths[:,None]*unit(w))
   d=(s[u]*a@P[u].T+x[-2:]-target[u])[valid]
   return np.r_[(d*(1+(norm(d)/16)**2)[:,None]**.5).ravel(),(norm(w)-1)*20,(x[-2:]-start)*.3,((w-v)*8).ravel(),((a-ref)*.14).ravel(),((a-other)*.15).ravel()]
  opt=least_squares(f,np.r_[prev.ravel(),start],max_nfev=36).x
  b[u]=opt[-2:]
  return unit(opt[:-2].reshape(-1,3))
 w=np.tile(v,(8,1,1))
 for _ in range(3):
  a=chain@(lengths[None,:,None]*w)
  w=np.array([single(u,w[u],(a[(u-1)%8]+a[(u+1)%8])/2) for u in range(8)])
 # Refine on all points. Conservative trust region around the multiview solution.
 for u in range(8):
  valid=np.isfinite(target[u,:,0])
  before=chain@(lengths[:,None]*w[u])
  limit=np.array([old[i,u,n][2] for n in nodes if (i,u,n) in old])
  def polish(x):
   d=x[:45].reshape(-1,3)
   q=chain@(lengths[:,None]*unit(d))
   r=((s[u]+x[-1])*q@P[u].T+b[u]+x[45:47]-target[u])[valid]
   return np.r_[r.ravel(),np.maximum(0,norm(r)-.8*limit)*12,((d-w[u])*7).ravel(),(q-before).ravel()*.12,x[45:47]*.23,x[-1]*130]
  z=least_squares(polish,np.r_[w[u].ravel(),0.,0.,0.],max_nfev=56).x
  if np.any(norm(((s[u]+z[-1])*(chain@(lengths[:,None]*unit(z[:45].reshape(-1,3))))@P[u].T+b[u]+z[45:47]-target[u])[valid])>limit):
   z=least_squares(lambda x:np.r_[polish(x),100*np.maximum(0,norm(((s[u]+x[-1])*(chain@(lengths[:,None]*unit(x[:45].reshape(-1,3))))@P[u].T+b[u]+x[45:47]-target[u])[valid])-.94*limit)],z,max_nfev=80).x
  w[u]=unit(z[:45].reshape(-1,3));b[u]+=z[45:47];s[u]+=z[-1]
 a=chain@(lengths[None,:,None]*w);fit=project(a,s,b)
 err=norm(fit[k,j]-t)
 print(i,round(scale,2),round(np.median(err),2),round(err.max(),2),[(u,nodes[l],round(e,1)) for u,l,e in zip(k,j,err) if e>16])
 return ref,a,b,s,fit,coarse,original,scale0
sol={i:solve(i) for i in range(1,18)}
names={int(r['採用原本'][4:6]):r['主要点'] for r in read(art/'views.csv')}
faces=read(base/'face.csv')
tips=read(base/'reach.csv')
edges={n:[nodes[p],float(l)] for n,p,l in zip(nodes[1:],par,lengths)}
def extend(i,a,k=None):
 xyz={n:x for n,x in zip(nodes,a)}
 def child(n,m,v):
  edges[n]=[m,float(norm(v))]
  xyz[n]=xyz[m]+v
 child('spine','C',xyz['J']*.47);edges['J']=['spine',lengths[0]*.53]
 child('neck','N',(xyz['O']-xyz['N'])*.42);edges['O']=['neck',lengths[2]*.58]
 y,p,r=np.radians([float(faces[i-1][n]) for n in ('yaw_right','pitch_down','roll_to_right')])
 def turn(v):
  x,h,z=v;x,h=x*np.cos(r)-h*np.sin(r),x*np.sin(r)+h*np.cos(r)
  h,z=h*np.cos(p)-z*np.sin(p),h*np.sin(p)+z*np.cos(p)
  return np.array([x*np.cos(y)-z*np.sin(y),h,z*np.cos(y)+x*np.sin(y)])
 child('front','O',turn([0,-21,33]));child('top','O',turn([0,33,0]))
 for W,A,F,L,T,B in ['WAFPTB','wafptb']:
  # Orient the finger ray from measured glove colour extents.
  rows=[r for r in tips if int(r['pose'])==i and r['joint']==W]
  m=np.eye(3)*.55;v=unit(xyz[W]-xyz['E' if W=='W' else 'e'])*.55
  for row in rows:
   u=int(row['deg'])//45
   d=np.array([float(row['color_edge_'+s])-float(row[s]) for s in 'xy'])
   wt=3. if u==k else 1.
   m+=wt*P[u].T@P[u];v+=wt*P[u].T@d/54
  g=unit(np.linalg.solve(m,v))
  if (i,k)==(8,3):g=unit([0,-1,0]) if W=='W' else unit([1,.12,.5])
  child(L,W,g*26);child(F,L,g*27)
  h=np.radians(30 if (i,A) in ((4,'A'),(10,'a'),(11,'A')) else 0)
  child(B,A,np.array([0,-44*np.cos(h)+13*np.sin(h),-13*np.cos(h)-44*np.sin(h)]))
  child(T,B,np.array([0,-58*np.sin(h),58*np.cos(h)]))
 return {n:np.round(x,7).tolist() for n,x in xyz.items()}
poses=[];records=[]
for i,(ref,a,b,s,fit,coarse,original,scale0) in sol.items():
 views=[]
 for k in range(8):
  pts={}
  for n in nodes:
   key=(i,k,n)
   if key not in obs:continue
   z=obs[key];pts[n]=z.tolist();j=ix(n)
   was,kind,e0=old[key]
   records.append([i,k*45,was,n,kind,*z,*fit[k,j],e0,norm(coarse[k,j]-z),norm(fit[k,j]-z)])
  views.append(dict(scale=s[k],origin=b[k].tolist(),rawScale=scale0[k],rawOrigin=original[k].tolist(),points=pts,xyz=extend(i,a[k],k)))
 poses.append(dict(id=i,title=names[i],common=extend(i,ref),views=views))
head='pose deg v1_joint joint source x y fitted_x fitted_y v1_px common_px v2_px'
write('all.csv',head,records);write('targets.csv',head,[r for r in records if r[-3]>25])
data=dict(axes='X character left, Y up, Z forward',edges=edges,poses=poses)
(root/'skeleton.json').write_text(json.dumps(data,ensure_ascii=False,indent=1,allow_nan=False)+'\n')
(root/'model.js').write_text('const model='+json.dumps(data,ensure_ascii=False,allow_nan=False)+';\n')
