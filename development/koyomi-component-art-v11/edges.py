from base import *
def ring(im,u,v):
 t=np.arange(48)*np.pi/24;r=np.arange(1,4.5,.05)[:,None]
 line=cv.remap(im,(u+r*np.cos(t)).astype('f'),(v+r*np.sin(t)).astype('f'),cv.INTER_LINEAR)
 return np.std(np.argmax(line>140,axis=0)*.05)
def edge(im,u,v):
 x,y=round(u),round(v);a=im[y-16:y+17,x-16:x+17]
 Y,X=np.indices(a.shape);r=np.hypot(X-16,Y-16)
 m=(r>7)&(r<=14)&(cv.Canny(a,60,120)>0)
 # Local change of direction along the intensity contour
 t=cv.GaussianBlur(a.astype('f'),(5,5),1.)
 gy,gx=np.gradient(t);s=np.hypot(gy,gx)+.01
 k=np.gradient(gy/s,axis=0)+np.gradient(gx/s,axis=1)
 return float(np.mean(np.abs(k[m]))) if m.any() else 0
out=[]
for k in targets:
 a=cv.imread(str(B/vs[k][4]),0);b=cv.imread('adjusted/'+'-'.join(k)+'.png',0)
 for j,q in js[k].items():
  if q[-1]!='検出':continue
  u,v=map(float,q[12:14]);c=k[0]=='cardigan' and j in 'wW'
  out.append([*k,j,ring(a,u,v),ring(b,u,v),edge(a,u,v) if c else '',edge(b,u,v) if c else ''])
with open('edges.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('部位 番号 角度 印 v10白縁内径半径標準偏差 v11白縁内径半径標準偏差 v10袖口近傍曲率 v11袖口近傍曲率'.split());w.writerows(out)
for n in (4,6):
 q=np.array([r[n:n+2] for r in out if r[n]!=''])
 if len(q):print(len(q),q.mean(0),sum(q[:,1]>q[:,0]))
