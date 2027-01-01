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
scan=ct.CDLL('./continuous.dylib').scan
scan.argtypes=[ct.c_void_p]*4+[ct.c_int]+[ct.c_void_p]*2
labels,sizes=zip(*csv.reader(open('parts.csv')))
t=frames[0][1]
assert all(np.array_equal(t,u) for v,u in frames)
owner=np.repeat(np.arange(len(labels),dtype='i'),list(map(int,sizes)))
part=owner[t[:,0]].copy()
skip=np.zeros((32,32),'i')
def test(a,b,tri=t,ids=part):
 c=np.zeros_like(skip);proof=c.copy()
 bad=scan(a.ctypes.data,b.ctypes.data,tri.ctypes.data,ids.ctypes.data,len(tri),c.ctypes.data,proof.ctypes.data)
 return bad,c,proof
strength=json.loads(Path('strength.js').read_text().split('=')[1][:-2])
def run(x):
 i,f,side=x
 a,b=[frames[j][0] for j in tracks[i][f:f+2]]
 if side:a,b=correct(a,strength[f]*side),correct(b,strength[f+1]*side)
 bad,c,proof=test(a,b)
 return [i,f,side,bad,int(np.trace(c)),int(c[~allowed].sum()),int((1-proof[allowed]).sum()),*c[allowed]]
jobs=[(i,f,z) for i,tr in enumerate(tracks) for z in ([0,.04296875,.15625,.31640625,.5,.68359375,.84375,.95703125,1] if i==2 else [0]) for f in range(len(tr)-1)]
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
with ThreadPoolExecutor(5) as e:
 rows=list(e.map(run,jobs))
with open('intervals.csv','w') as out:
 w=csv.writer(out,lineterminator='\n')
 w.writerow(['motion','start_frame','side_gain','degenerate','self','unexpected_including_self','unconfirmed_links']+[labels[l]+'-'+labels[r] for l,r in zip(*allowed.nonzero())])
 w.writerows(rows)
print(len(rows),np.sum(np.array(rows)[:,3:7],axis=0))
assert not np.any(np.array(rows)[:,3:7])
out=Path('obj');out.mkdir(exist_ok=True)
with open('travel.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['motion','max_step_px','start_frame','vertex'])
 for i,(name,tr) in enumerate(zip(json.load(open('volumes.json')),tracks)):
  v=np.stack([frames[j][0] for j in tr])
  assert np.array_equal(v[0],v[-1])
  speed=np.linalg.norm(np.diff(v,axis=0),axis=2)
  w.writerow([name,speed.max(),*np.unravel_index(speed.argmax(),speed.shape)])
  def export(key,q):
   with open(out/(name+'-'+key+'.obj'),'w') as obj:
    np.savetxt(obj,q,fmt='v %.17g %.17g %.17g')
    np.savetxt(obj,t+1,fmt='f %d %d %d')
  for k in [[0,48],[50],[29,60],[45,105],[42,116],[68],[54]][i]:export('%03d'%k,v[k])
  if i==2:export('060-fixed270',correct(v[60],strength[60]))
