import numpy as np, cv2 as cv, csv, json, hashlib
from pathlib import Path
from scipy.spatial.distance import cdist
root=Path(__file__).resolve().parent
def sheet(p):
 f=root.parent/'koyomi-seven-motion-v2'/'src'/(p+'.png')
 if not f.exists():f=root.parent/('koyomi-breath-art-v1' if len(p)>2 else 'koyomi-base-motion-art-v2/art')/(p+'.png')
 return f
def detect(a):
 b,g,r=a.astype(float).transpose(2,0,1)
 _,lab,st,c=cv.connectedComponentsWithStats(((r<99)&(g<112)&(b-r>10)).astype('uint8'))
 z=[]
 for i,(x,y,w,h,n) in enumerate(st[1:],1):
  if not (3<=n<110 and 2<=w<=13 and 2<=h<=13):continue
  u,v=c[i];theta=np.arange(36)*np.pi/18
  white=max((a[np.rint(v+d*np.sin(theta)).astype(int),np.rint(u+d*np.cos(theta)).astype(int)].min(1)>174).mean() for d in np.arange(2,7.6,.25))
  if white>=.78 and n>=5:z.append([round(u,2),round(v,2)])
 return sorted(z,key=lambda v:v[1])
P=[f'{i:02}' for i in range(7,16)]+['inhale','exhale']
images={};dots={}
for p in P:
 a=cv.imread(str(sheet(p)));assert a.shape==(1086,1448,3)
 for j in range(8):
  k=p+str(j);x=j%4*362;y=j//4*543
  images[k]=a[y:y+543,x:x+362];dots[k]=detect(images[k])
if __name__=='__main__':
 for k,v in dots.items():print(k,' '.join('%d,%d'%(round(x),round(y)) for x,y in v))
