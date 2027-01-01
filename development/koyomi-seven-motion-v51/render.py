from motion import *
from pathlib import Path
import cv2 as c
c.setNumThreads(1)
def pre(a):
 a=a.astype('float32')
 a[:,:,:3]*=a[:,:,3:4]/255.
 return a.astype('uint8')
art={f.stem:pre(c.imread(str(f),-1)) for f in Path('parts').glob('*.png')}
for j in range(8):
 art['base'+str(j)]=np.vstack([art[k+str(j)] for k in ('shirt','waist','legs','feet')])
X,Y=np.meshgrid(np.arange(362,dtype='f'),np.arange(543,dtype='f'))
def add(dst,p):
 dst[:]=c.add(p[:,:,:3],c.multiply(dst,c.cvtColor(255-p[:,:,3],c.COLOR_GRAY2BGR),scale=1/255))
def place(dst,p,src,xy,ang=0,w=1,h=1):
 a,b=cos(ang),sin(ang)
 R=np.array([[a*w,-b*h],[b*w,a*h]])
 z=np.column_stack((R,np.array(xy)-R@src))
 x,y=xy;d=int(max(p.shape)*max(abs(w),abs(h)))+4
 l=max(int(x)-d,0);r=min(int(x)+d,362);top=max(int(y)-d,0);bottom=min(int(y)+d,543)
 z[:,2]-=[l,top]
 add(dst[top:bottom,l:r],c.warpAffine(p,z,(r-l,bottom-top)))
def rod(dst,name,start,end,a,b,wide=1):
 dx,dy=np.subtract(end,start);sx,sy=np.subtract(b,a)
 place(dst,art[name],a,start,atan2(dy,dx)-atan2(sy,sx),wide,hypot(dx,dy)/hypot(sx,sy))
# Maps move eye, ear and profile landmarks together as the head turns
features=[
 [(50,80),(30,57),(24,36),(38,40),(51,79),(82,84),(80,95),(62,89)],
 [(26,50),(10,22),(33,35),(48,76),(85,87),(80,96),(57,85),(38,69)],
 [(63,90),(33,65),(28,53),(12,24),(32,34),(44,72),(80,82),(76,90)]]
def coords(a,eyes):
 lo=[];hi=[]
 for row in a[:,:,3]:
  z=np.where(row>120)[0]
  lo.append(z[0] if len(z) else 64);hi.append(z[-1] if len(z) else 66)
 y=np.arange(100)
 strength=np.interp(y,[0,28,45,70,88,99],[0,0,1,1,0,0])
 lo=np.array(lo,dtype=float);hi=np.array(hi,dtype=float)
 x1,x2=[(lo+(hi-lo)*f)*(1-strength)+strength*eye for f,eye in zip((.3,.7),eyes)]
 return np.array([lo,np.clip(x1,lo+.2,hi-.5),np.clip(x2,lo+.5,hi-.2),hi]).T
coord={(k,j):coords(art[tag+str(j)],features[k][j]) for k,tag in enumerate(('head','ref12','ref13')) for j in range(8)}
def face(j,t,m,b):
 p=art['head'+str(j)]
 if t:
  k=(j+(-1 if t>0 else 1))%8;v=abs(t);q=art[('ref13' if t>0 else 'ref12')+str(j)]
  # measured crown/brow/eye travel by view
  src=coord[0,j];tar=coord[2 if t>0 else 1,j]
  nodes=(1-v)*src+v*tar
  xx=X[0,:130];yy=Y[:100,:130]
  def align(a,ref):
   dx=np.array([np.interp(xx,l,r-l) for l,r in zip(nodes,ref)],'f')
   return c.remap(a,xx+dx,yy,c.INTER_LINEAR)
  blend=ease((v-.29)/.42)
  p=c.addWeighted(align(p,src),1-blend,align(q,tar),blend,0)
 if m and j in (0,1,2,6,7):
  p=p.copy();a=art['mouth'+str(j)];x=[65,42,30,0,0,0,86,78][j]
  over=c.warpAffine(a,np.array([[.68+.32*m,0,x-7*(.68+.32*m)],[0,m,84-7*m]],'f'),(130,100))
  p=c.add(over,c.multiply(p,np.repeat((255-over[:,:,3:4]),4,2),scale=1/255))
 if b and j in (0,1,7):
  yy=Y[:100,:130];xx=X[:100,:130]
  p=c.remap(p,xx,yy-(12 if not j else 6)*b*np.sin(np.clip((yy-5)/95,0,1)*pi),c.INTER_LINEAR)
 return p
def upright(key,pivot,rotation,mirror):
 R=c.getRotationMatrix2D(pivot,rotation,1)
 R[:,2]+=np.array([23,6])-pivot
 a=c.warpAffine(art[key],R,(47,72))
 if mirror:a=a[:,::-1].copy()
 return a
def handmaps(a):
 y,x=np.nonzero(a[:,:,3]>90)
 length=y.max()-6
 yy=6+(np.arange(72)-6)*length/59
 p=c.remap(a,X[:72,:47],np.broadcast_to(yy[:,None],(72,47)).astype('f'),c.INTER_LINEAR)
 l=[];r=[]
 for row in p:
  z=np.where(row[:,3]>95)[0]
  l.append(z[0] if len(z) else 22);r.append(z[-1] if len(z) else 24)
 return p,np.array(l,'f')[:,None],np.array(r,'f')[:,None]
hands={}
for K in ('0','1'):
 for front in (True,False):
  for direction in (-1,1):
   for key,pivot,angle in [('bow'+K,(23,6),0),('wave',(20,60),180),('explain',(61,26),90)]:
    a=upright('hand'+K,(17,5),0,not front)
    b=upright(key,pivot,angle,direction<0 and not key.startswith('bow'))
    hands[K,front,key,direction]=handmaps(a),handmaps(b)
def interhand(pair,f):
 (a,l,r),(b,L,R)=pair
 left=l+(L-l)*f;span=np.maximum(1,r+(R-r)*f-left)
 u=(X[:72,:47]-left)/span
 def fit(a,l,r):return c.remap(a,l+u*np.maximum(1,r-l),Y[:72,:47],c.INTER_LINEAR)
 return c.addWeighted(fit(a,l,r),1-f,fit(b,L,R),f,0)
def view(i,u,j):
 g,e,b,s,t,m,h=[u if i==k else 0 for k in range(7)]
 Z=sin(j*pi/4);C=cos(j*pi/4)
 p=pose(i,u)
 def proj(key):
  x,y,z=p[key];return np.array([x*C-z*Z,y])
 dst=np.full((543,362,3),255,np.uint8)
 # artwork shoulder centers for each view, near and far
 shoulders=[(141,219),(146,205),(169,183),(213,150),(220,142),(204,142),(168,179),(145,204)]
 def arm(k):
  d=k*2-1;K=str(k);v=0 if k else g;q=0 if k else e
  off=shoulders[j][k]-39*d*C
  a,r,w=[proj((n,k))+[off,0] for n in ('shoulder','elbow','wrist')]
  if j in (1,3,5,7):
   a[0]+=(180-shoulders[j][k])*.13
  # Converge the hands on the fronts of the thighs.
  w[0]+=b*(180-off-3*d*C-14*Z)
  if j in (2,6):
   w[0]+=(-9*Z)*(1-b-v-q)
  if j in (1,3,5,7):
   w[0]+=d*C*7*(1-b-v-q)
  if v or q:
   w[0]+=q*[-1,0,0,-57,0,-5,0,-34][j]+v*[-5,0,0,38,4,0,0,0][j]
   w[0]+=(v+q)*[0,0,-12,-6,0,7,14,-12][j]
  color=(89,87,221) if k==0 else (167,148,7)
  c.circle(dst,tuple(np.rint(a+[0,7]).astype(int)),10,color,-1,c.LINE_AA)
  rod(dst,'upper' +K,a,r,(32,12),(32+12*d,86))
  # Continuous cover around the elbow and wrist
  def joint(pos,size):
   x,y=np.rint(pos).astype(int)
   c.circle(dst,(x,y),size+1,(250,250,255),-1,c.LINE_AA)
   c.circle(dst,(x,y),size-1,(76,42,10),-1,c.LINE_AA)
  c.circle(dst,tuple(np.rint(r).astype(int)),9,(186,212,254),-1,c.LINE_AA)
  rod(dst,'arm'+K,r,w,(32,7),(32+d*14,69))
  joint(a,4);joint(r,4)
  angle=atan2(w[1]-r[1],w[0]-r[0])-pi/2
  if v or q or b:
   direction=-1 if j in (4,5,6) else 1
   ang=direction*(3.03*v+1.48*q)-d*.045*b
   factor=ease(b/.62) if b else ease((v+q-.21)/.52)
   key='bow'+K if b else ('wave' if v else 'explain')
   raw=hands[K,C>=-1e-6,key,direction]
   shape=interhand(raw,factor)
   place(dst,shape,(23,6),w,ang,(1-.45*abs(Z)*b),1)
  else:
   place(dst,art['hand'+K],(17,5),w,0,1 if C>=-1e-6 else -1)
  joint(w,4)
 def body():
  base=art['base'+str(j)]
  if b or s or h:
   y=np.arange(543);x=15*s*C
   px=np.interp(y,[0,111+24*b,158+14*b,244,369,466],[x-54*b*Z,x-38*b*Z,x-(9*b+2*h)*Z,x+38*b*Z,x*.54+16*b*Z,0]).astype('f')[:,None]
   if b: px=c.GaussianBlur(px,(1,81),14)
   xx=X-px-100;yy=Y-99
   if b:
    yy=yy-np.interp(y,[0,135,172,244,369],[27,24,14,0,0]).astype('f')[:,None]*b
   if h:
    z=np.exp(-((Y-145)/40)**2)
    xx-=h*(xx-80)*.046*z; yy+=2*h*np.clip((220-Y)/70,0,1)
   if s:
    loose=np.clip(.5-(xx-80)*C*np.sign(s)/28,0,1)
    bend=(np.maximum(0,1-abs(Y-369)/96)**2)*loose
    xx+=6*abs(s)*Z*bend;yy+=1.6*abs(s)*bend-1.1*s*s*np.maximum(0,1-abs(Y-244)/100)
   add(dst,c.remap(base,xx.astype('f'),yy.astype('f'),c.INTER_LINEAR))
  else:add(dst[99:,100:260],base)
  hc=proj('head')+[180,0]
  pt=(int(180+15*s*C-38*b*Z+[0,3,-1,0,0,-5,-8,-6][j]),int(97+24*b-2*h))
  if j in (2,6):
   c.line(dst,(pt[0],pt[1]+17),(pt[0],pt[1]+30),(93,212,248),21,c.LINE_AA)
  c.line(dst,pt,(int(hc[0]+17*b*Z),int(hc[1]+19)),(177,206,249),20,c.LINE_AA)
  place(dst,face(j,t,m,b),(65,54),hc,-.65*b*Z)
 near=[(0,1),(1,),(1,),(1,),(),(0,),(0,),(0,)][j]
 for k in (0,1):
  if k not in near:arm(k)
 body()
 for k in near:arm(k)
 return dst
if __name__=='__main__':
 for n,(i,u) in enumerate([(0,0),(0,1),(1,1),(2,1),(4,-.5),(0,.5),(5,1),(3,1)]):
  a=np.hstack([view(i,u,j)[0:338,70:292] for j in range(8)])
  c.imwrite(f't{n}.png',a)
