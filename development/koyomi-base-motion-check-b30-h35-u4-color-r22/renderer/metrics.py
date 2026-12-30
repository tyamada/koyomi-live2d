from extract import *
import csv
def isolate(img,art):
 b,g,r=c.split(img.astype('int16'))
 if art:m=img.min(2)<218
 else:
  m=((r-b>17)|(img.max(2)<182)|(r-g>20))
  m|=(b>r+6)&(b>205)&(r>190)&(r<242)&(np.indices(m.shape)[0]<300)&(np.abs(np.indices(m.shape)[1]-260)<100)
  if k>=6:m[18:284,402:]=0
  m[703:,435:]=0
 _,l,st,_=c.connectedComponentsWithStats(m.astype('uint8'))
 ids=sorted([i for i in range(1,len(st)) if st[i,4]>13000],key=lambda i:(st[i,1]>400,st[i,0]))
 if not art:
  mask=np.isin(l,np.where(st[:,4]>4500)[0][1:]);l=mask.astype("uint8");yy,xx=np.where(mask);st[1,:4]=xx.min(),yy.min(),np.ptp(xx)+1,np.ptp(yy)+1;ids=[1]
 assert len(ids)==(8 if art else 1)
 for i in ids:
  x,y,w,h,_=st[i];m=(l==i).astype('uint8')
  xx=np.where(m[y+h-round(h*.049):y+h])[1]
  scale=727/h;origin=(int(xx.min())+int(xx.max()))/2
  M=np.array([[scale,0,300-scale*origin],[0,scale,741-scale*(y+h)]])
  a=c.warpAffine(img,M,(600,755),borderValue=(255,255,255))
  mask=c.warpAffine(m,M,(600,755),flags=0)>0
  a[~mask]=255
  yield a,mask,h
def span(m):
 y,x=np.where(m)
 return int(np.ptp(x)+1),round((int(x.max())+int(x.min()))/2-300,1)
def iou(m,n):return round(100*(m&n).sum()/(m|n).sum(),2)
def fit(img):
 b,g,r=c.split(img.astype('int16'))
 nav=(b-r>10)&(b<150)&(g<105)
 def edge(lo,hi):
  y,x=np.where(nav[lo:hi]);return [int(y.min()+lo),int(y.max()+lo)]
 def width(y):
  v=np.where(nav[y])[0];return 0 if not len(v) else int(np.ptp(v)+1)
 def core(y):
  v=np.where(img[y].min(1)<217)[0]; return int(np.ptp(v)+1)
 return [*edge(290,504),*edge(520,708),width(410),width(600),core(85),core(206),core(305)]
def samples(k1,v):
 global k
 k=k1
 for d,(a,m,h) in enumerate(isolate(c.imread(str(sorted((Z/'art').glob('*png'))[k-1])),True)):
  y=d//4*779;x=d%4*520
  b,n,H=next(isolate(v[y:y+779,x:x+520],False))
  yield a,b,fit(a),fit(b)
