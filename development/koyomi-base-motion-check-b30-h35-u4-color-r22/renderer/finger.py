from metrics import *
import metrics
metrics.k=3
paths=[Path(os.environ['Y17'])/'view-3.mp4',Path(os.environ['Y21'])/'play-3.mp4',Path('play-3.mp4')]
caps=[c.VideoCapture(str(k)) for k in paths]
rows=[]
for j in range(150):
 imgs=[cap.read()[1] for cap in caps]
 for d,x in [(135,480),(225,1440)]:
  # Near-hand centres in the lossless source, interpolated through the bow.
  key=[0,10,15,25,35,50,95,110,125,140,149]
  offset=[68,85,90,72,44,40,40,44,78,72,68]
  height=[642,642,642,650,661,665,665,662,646,642,642]
  u=x+int(round(np.interp(j,key,offset)))*(1 if d==135 else -1)
  v=int(round(np.interp(j,key,height)))
  crop=[im[v-22:v+22,u-20:u+20] for im in imgs]
  if j==75:
   panels=[]
   for image,title in zip(crop,['RGB','r21','r22']):
    block=np.full((490,420,3),(55,39,43),np.uint8)
    block[45:485,10:410]=c.resize(image,(400,440),interpolation=c.INTER_NEAREST)
    c.putText(block,f'{d} deg     {title}',(24,32),0,.8,(245,245,245),2,16)
    panels.append(block)
   if d==135:top=np.hstack(panels)
   else:c.imwrite('fingertips.png',np.vstack([top,np.hstack(panels)]))
  rows.append([d,300+j,u,v,*[np.mean(np.abs(im.astype(float)-crop[0])) for im in crop[1:]]])
np.savetxt('fingertips.csv',rows,fmt=['%d']*4+['%.6f']*2,delimiter=',',header='deg,frame,x,y,r21_rgb_mae,r22_rgb_mae',comments='')
for d in [135,225]:
 a=np.array(rows);e=a[a[:,0]==d,4:]
 print(d,'mean',e.mean(0),'peak bow',e[75],'worse',sum(e[:,1]>e[:,0]))
 assert e[:,1].mean()<=e[:,0].mean()
