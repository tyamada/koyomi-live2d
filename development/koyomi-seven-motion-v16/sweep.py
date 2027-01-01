from stance import correct,ref_shift,markers
from pathlib import Path
import sys,ctypes as ct,struct,json,csv,hashlib,base64,gzip
import cv2 as cv,numpy as np
v2,v4,v14=map(Path,['../koyomi-seven-motion-v2','../koyomi-seven-motion-v4','../koyomi-seven-motion-v14'])
data=json.loads(Path('samples.json').read_text())
idx,text=Path('frames.js').read_text().splitlines()
tracks=json.loads(idx.split('=',1)[1][:-1])
raw=gzip.decompress(base64.b64decode(text.split('"')[1]))
frames=[];pos=0
while pos<len(raw):
 n,m=struct.unpack_from('<II',raw,pos);pos+=8
 v=np.frombuffer(raw,'<f8',3*n,pos).reshape(n,3);pos+=24*n
 t=np.frombuffer(raw,'<u2',3*m,pos).astype(np.int32).reshape(m,3);pos+=6*m
 frames.append((v,t))
from concurrent.futures import ThreadPoolExecutor
scan=ct.CDLL('./sweep.dylib').scan
scan.argtypes=[ct.c_void_p]*6+[ct.c_int]+[ct.c_void_p]*2
labels,sizes=zip(*csv.reader(open('parts.csv')))
t=frames[0][1]
assert all(np.array_equal(t,u) for v,u in frames)
owner=np.repeat(np.arange(len(labels),dtype='i'),list(map(int,sizes)))
part=owner[t[:,0]].copy()
skip=np.zeros((32,32),'i')
def test(a,b,tri=t,ids=part,left=None,right=None):
 c=np.zeros_like(skip);proof=c.copy()
 if left is None:left,right=a,b
 bad=scan(a.ctypes.data,b.ctypes.data,left.ctypes.data,right.ctypes.data,tri.ctypes.data,ids.ctypes.data,len(tri),c.ctypes.data,proof.ctypes.data)
 return bad,c,proof
strength=json.loads(Path('strength.js').read_text().split('=')[1][:-2])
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
sole=frames[0][0][:,1]==532
assert sole.sum()==4 and all(np.array_equal(v[sole],frames[0][0][sole]) and v[:,1].max()==532 for v,_ in frames)
def interval(job):
 i,k=job
 a,b=[frames[j][0] for j in tracks[i][k:k+2]]
 u,v=(correct(a,strength[k])-a,correct(b,strength[k+1])-b) if i==2 else (0.,0.)
 def inspect(l,r,depth):
  bad,c,proof=test(a+l*u,b+l*v,left=a+r*u,right=b+r*v)
  errors=[bad,int(c[~allowed].sum()),int((1-proof[allowed]).sum())]
  if any(errors) and i==2 and depth<6:
   mid=(l+r)*.5
   return inspect(l,mid,depth+1)+inspect(mid,r,depth+1)
  return [[i,k,l,r,*errors]]
 return inspect(0,1,0)
jobs=[(i,k) for i,tr in enumerate(tracks) for k in range(len(tr)-1)]
with ThreadPoolExecutor(5) as pool:
 rows=[row for batch in pool.map(interval,jobs) for row in batch]
with open('sweep.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('motion start gain_min gain_max degenerate unexpected unconfirmed'.split());w.writerows(rows)
print(len(rows),np.sum(np.array(rows)[:,4:],0))
assert not np.any(np.array(rows)[:,4:])
# Bound horizontal projection for every angle and every frame pair.
# First take the extrema over time and view correction, then bound each
# 0.1-degree angular cell from its centre using the maximum radial derivative.
camera=np.array(json.loads(Path('camera.js').read_text().split('=')[1].strip()[:-1]))[:,0]
def origin(deg):
 t=deg/45;i=np.floor(t).astype(int);u=t-i
 return camera[i%8]+(camera[(i+1)%8]-camera[i%8])*u*u*(3-2*u)
degrees=np.arange(3600)/10
left=np.minimum(origin(degrees),origin(degrees+.1))
right=np.maximum(origin(degrees),origin(degrees+.1))
theta=np.deg2rad(degrees+.05)
rot=np.stack([np.cos(theta),-np.sin(theta)])
with open('framing.csv','w') as out:
 w=csv.writer(out,lineterminator='\n');w.writerow(['motion','left','right','top','bottom','sole_drift'])
 for i,tr in enumerate(tracks):
  A=np.stack([frames[k][0] for k in tr])
  if i==2:A=np.vstack([A,np.stack([correct(v,strength[j]) for j,v in enumerate(A)])])
  drift=np.ptp(A[:,sole],axis=0).max()
  cloud=A.reshape(-1,3)
  from scipy.spatial import ConvexHull
  xz=cloud[:,[0,2]];h=xz[ConvexHull(xz).vertices]
  pad=np.linalg.norm(h,axis=1).max()*np.pi/3600
  xx=h@rot
  margins=[8+(left+xx.min(axis=0)).min()-pad,370-(right+xx.max(axis=0)).max()-pad,cloud[:,1].min(),543-cloud[:,1].max()]
  w.writerow([i,*margins,drift])
  assert min(margins)>8 and drift==0
