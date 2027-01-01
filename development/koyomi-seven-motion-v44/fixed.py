import mesh as m
import numpy as np,struct,gzip,base64,json
from pathlib import Path
class Block:
 def __init__(self,v,t):
  self.v=v;self.t=t
 def warp_batch(self,fun):return Block(fun(self.v),self.t)
def block(obj):
 q=obj.to_mesh64()
 return Block(np.array(q.vert_properties),np.array(q.tri_verts))
sphere=block(m.M.sphere(1,12))
def loft(rows,n=20,side=m.X,depth=m.Z):
 c,s,t=m.pattern(n,len(rows))
 v=np.vstack([p+c[:,None]*x*side+s[:,None]*z*depth for p,(x,z) in rows])
 return Block(v,t)
def combine(parts):
 v=[];t=[];i=0
 for b in parts:
  t.append(b.t+i);v.append(b.v);i+=len(b.v)
 return Block(np.vstack(v),np.vstack(t))
m.loft=loft
m.oval=lambda c,r:Block(c+sphere.v*r,sphere.t)
m.union=combine
labels='head nose neck earR earL trunk legR footR legL footL upperR foreR upperL foreL'.split()+[x+s for s in 'RL' for x in 'palm index middle ring little thumb'.split()]
def make(row):
 h,c,l,a,b=m.shape(np.asarray(row).reshape(-1,7))
 parts=h+[c]+[block(x) if isinstance(x,m.M) else x for x in l]+a+b
 sizes=[len(x.v) for x in parts[:-2]]+[80,50,50,50,50,50]*2
 q=combine(parts)
 # Ease the outer right heel at the top ring, keeping both supports fixed.
 foot=parts[7].v;top=np.where(foot[:,1]==foot[:,1].min())[0]
 q.v[sum(sizes[:7])+top[foot[top,0].argmin()],0]+=.026
 return q.v,q.t.astype('<u2'),sizes
