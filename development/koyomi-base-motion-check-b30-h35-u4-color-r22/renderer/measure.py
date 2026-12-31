from metrics import *
import metrics,sys
metrics.k=3
art=list(isolate(c.imread(str(sorted((Z/'art').glob('*png'))[2])),True))
for file in sys.argv[1:]:
 pair=int(file[-5])
 cap=c.VideoCapture(file);cap.set(1,75);a=cap.read()[1];cap.release()
 for x,d in zip([480,1440],[(0,4),(1,7),(2,6),(3,5)][pair]):
  b,n,_=next(isolate(a[195:974,x-260:x+260],False))
  print(file,d*45,iou(art[d][1],n),np.subtract(fit(b)[:2],fit(art[d][0])[:2]))
