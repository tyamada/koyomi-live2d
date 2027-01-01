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
from fixed import make
from stance import amplitude
def key(row):
 x=np.reshape(row,(-1,7))
 v,u,s=make(row)
 assert np.array_equal(t,u) and np.array_equal(v[sole],frames[0][0][sole])
 return v,correct(v,amplitude(x))
def scanpair(ab):
 (a,c),(b,d)=ab
 bad,h,p=test(a,b,left=c,right=d)
 return (bad,[(labels[i],labels[j]) for i,j in zip(*(h*~allowed).nonzero())],int((1-p[allowed]).sum()))
if __name__=='__main__':
 for num in map(int,sys.argv[1:]):
  vs=[key(x) for x in json.load(open('cache/%d.json'%num))['samples'][::4]]
  with ThreadPoolExecutor(5) as e:bad=[(i,r) for i,r in enumerate(e.map(scanpair,zip(vs,vs[1:]))) if any(r)]
  print(num,len(bad),bad[:2],bad[-1:],flush=True)
