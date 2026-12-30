from metrics import *
import metrics
metrics.k=3
frames=[408,409,410,411,412,413]
sheet=np.full((920,1600,3),(49,38,41),'uint8')
def label(text,x,y,scale=.7,color=(245,245,245)):
 c.putText(sheet,text,(x,y),0,scale,color,2,16)
label('225 deg   /   Hem position   /   normalised height 727 px',28,43,.92)
for j,i in enumerate(frames):label('F%d'%i,218+j*240,98)
for row,(title,p) in enumerate([('RGB',Path(os.environ['Y17'])/'view-3.mp4'),('r21',Path(os.environ['Y21'])/'play-3.mp4'),('r22',Path('play-3.mp4'))]):
 cap=c.VideoCapture(str(p));cap.set(1,108)
 top=125+row*260
 label(title,30,top+95,.92)
 vals=[]
 for j,i in enumerate(frames):
  im=cap.read()[1]
  b=next(isolate(im[195:974,1180:1700],False))[0]
  y=fit(b)[1];vals.append(y)
  x=128+j*240
  sheet[top:top+192,x:x+232]=c.resize(b[399:447,231:289],(232,192),interpolation=c.INTER_NEAREST)
  for dx in (0,214):c.line(sheet,(x+dx,top+122),(x+dx+17,top+122),(0,152,246),2)
  label(str(y)+' px',x+66,top+224,.78,(180,242,250) if j in (2,3) else (245,245,245))
 cap.release()
 label('d = %d'%abs(vals[3]-vals[2]),24,top+145,.65)
c.imwrite('transition.png',sheet)
