import os,json,math,csv,sys
from pathlib import Path
import numpy as np,cv2 as cv
cv.setNumThreads(1)
P=Path(os.getenv('P','..'));V=P/'koyomi-component-art-v2'
D=json.loads(Path('observations.json').read_text())
def tile(im,k):
 h,w=im.shape[:2];y=k//4;x=k%4
 return cv.resize(im[y*h//2:(y+1)*h//2,x*w//4:(x+1)*w//4],(362,543),interpolation=cv.INTER_AREA)
def marks(im):
 b,g,r=cv.split(im);gray=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
 n,lab,st,c=cv.connectedComponentsWithStats(((gray<133)&(b.astype(float)>r.astype(float)+9)).astype('uint8'))
 out=[]
 for idx,(x,y,w,h,a) in enumerate(st[1:],1):
  if not(3<=a<=85 and 2<=w<=10 and 2<=h<=10 and .5<w/h<2 and a>.42*w*h):continue
  x,y=np.round(c[idx]).astype(int)
  if not(6<x<356 and 6<y<537):continue
  reg=gray[y-6:y+7,x-6:x+7]
  yy,xx=np.ogrid[-6:7,-6:7];dist=np.hypot(xx+x-c[idx,0],yy+y-c[idx,1])
  rr=(a/np.pi)**.5
  ring=reg[(dist>rr+.15)&(dist<rr+1.9)]
  dark=int(reg[dist<=max(1,rr*.8)].min());contrast=round(float(np.mean(ring))-dark,2)
  if contrast>70 and (ring>175).mean()>.37:out.append([*c[idx],contrast,dark])
 return out
def match(im,joints):
 pts=marks(im);M={}
 for d,j,i in sorted((math.dist(v,p[:2]),j,i) for j,v in joints.items() for i,p in enumerate(pts)):
  if d>35:break
  if j in M or pts[i]==None:continue
  M[j]=[*[round(float(l),2) for l in pts[i]],round(d,3)];pts[i]=None
 return M
def mask(im):
 return ((im.max(2).astype(int)-im.min(2)>29)|(im.max(2)<122)).astype('uint8')
def crop(im,x,y,w,h):
 return im[max(0,int(y-h)):int(y+h),max(0,int(x-w)):int(x+w)]
def score(ref,a,d,p):
 x,y,r,yaw=d['head'];j=d['j'];m=match(a,j)
 # Face template displacement and relative likeness. Translation search only.
 top=max(0,int(y-.29*r));bottom=min(543,int(y+1.32*r));left=max(0,int(x-.83*r));right=int(x+.83*r)
 sx=max(0,left-35);sy=max(0,top-35)
 patch=ref[top:bottom,left:right]
 _,corr,_,(u,v)=cv.minMaxLoc(cv.matchTemplate(a[sy:bottom+35,sx:right+35],patch,cv.TM_CCOEFF_NORMED))
 dx=u+sx-left;dy=v+sy-top
 body=mask(ref);other=mask(a)
 start=int(y+1.85*r);body[:start]=0;other[:start]=0
 iou=(body&other).sum()/max(1,(body|other).sum())
 # Compare exposed base color fields after removing large intentional additions.
 ar=cv.cvtColor(ref,cv.COLOR_BGR2Lab);aa=cv.cvtColor(a,cv.COLOR_BGR2Lab)
 intact=cv.erode(body,np.ones((7,7),np.uint8))>0
 if p in ('cardigan','ribbon'):intact[:int(j.get('C',[0,245])[1]+35)]=False
 if p=='skirt':intact[int(j.get('C',[0,235])[1]-15):int(j.get('C',[0,235])[1]+125)]=False
 if p in ('shoes','socks'):intact[320:]=False
 color=np.linalg.norm(aa[intact].astype(float)-ar[intact].astype(float),axis=1)
 lab=float((color>28).mean()) if len(color) else 0
 # Count visible colored runs across several head sections, not hidden strands.
 reg=crop(a,x+dx,y+dy,1.53*r,1.65*r);h,s,b=cv.split(cv.cvtColor(reg,cv.COLOR_BGR2HSV))
 peak=0;hue=-1;area=0
 if p in ['bangs','side','back']:
  sel={'bangs':(h>144)|(h<6),'side':(h>=104)&(h<150),'back':(h>=34)&(h<=96)}[p]&(s>82)&(b>65)
  area=int(sel.sum())
  if area:
   hue=float(np.median(((h[sel].astype(int)+30)%180)-30))
   for line in sel:
    z=np.diff(np.r_[0,line.astype(int),0]);peak=max(peak,int(sum((np.where(z==-1)[0]-np.where(z==1)[0])>=3)))
 mm=list(m.values());missing=len(j)-len(mm)
 pos=sum(l[-1] for l in mm)+35*missing;ctr=sum(v[2] for v in mm)
 return dict(mark=m,miss=missing,offset=round(pos/len(j),3),contrast=round(ctr/len(j),2),iou=round(float(iou),5),face=round(corr,5),shift=[dx,dy],color=round(lab,5),runs=peak,hue=hue,area=area)
def run(src,folder):
 folder=Path(folder);folder.mkdir(exist_ok=True)
 refs={}
 for f in sorted(src.glob('*/*-??.png')):
  dest=folder/(f.stem+'.json')
  if dest.exists():continue
  p,i=f.stem.split('-');im=cv.imread(str(f))
  if im is None:continue
  if i not in refs:
   if i=='00':refs[i]=[cv.resize(cv.imread(str(P/f'koyomi-base-art-v1/art/{k*45:03}.png')),(362,543),interpolation=cv.INTER_AREA) for k in range(8)]
   else:
    b=cv.imread(str(P/f'koyomi-base-motion-art-v2/art/{i}.png'));refs[i]=[tile(b,k) for k in range(8)]
  rows=[score(refs[i][k],tile(im,k),D[f'{i}-{k*45:03}'],p) for k in range(8)]
  dest.write_text(json.dumps(rows))
if __name__=='__main__':
 run(V,'old');run(Path('raw'),'new')
