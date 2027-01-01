from pathlib import Path
import cv2 as c,numpy as np
from math import *
c.setNumThreads(1)
root=Path('parts');root.mkdir(exist_ok=True)
def sheet(f):
 a=c.imread(f+'.png');return [a[y:y+543,x:x+362] for y in (0,543) for x in range(0,1448,362)]
def cut(a,points):
 mask=np.zeros(a.shape[:2],np.uint8)
 c.fillPoly(mask,[np.array(points,np.int32)],255)
 mask=np.minimum(mask,np.clip((251-a.min(2).astype(float))*6,0,255).astype('uint8'))
 return np.dstack((a,mask))
def save(name,p):c.imwrite(str(root/(name+'.png')),p)
idle=sheet('idle')
# Outer boundaries of the torso below the shoulder, stopping at the thigh
edges=[
([(145,114),(147,166),(152,184),(148,215),(136,238),(126,272),(126,320)],[(215,114),(213,166),(209,184),(213,215),(224,238),(232,272),(232,320)]),
([(151,110),(145,128),(137,146),(146,184),(145,210),(129,256),(126,320)],[(197,110),(198,166),(194,183),(207,217),(217,263),(216,320)]),
([(114,110),(111,320)],[(190,110),(197,164),(192,185),(203,231),(207,265),(196,320)]),
([(162,110),(159,166),(149,194),(137,223),(128,270),(131,320)],[(209,110),(205,158),(199,184),(215,221),(219,260),(219,320)]),
([(145,114),(149,166),(153,184),(146,215),(132,245),(126,320)],[(215,114),(213,166),(208,184),(214,215),(228,245),(235,320)]),
([(148,110),(152,159),(155,184),(142,215),(129,251),(129,320)],[(191,110),(192,161),(200,195),(213,229),(220,265),(220,320)]),
([(157,110),(149,134),(156,182),(139,231),(138,274),(148,320)],[(246,110),(246,320)]),
([(152,110),(153,155),(155,185),(141,220),(125,265),(126,320)],[(201,110),(214,149),(201,185),(211,229),(221,263),(220,320)])]
# Reconstruct the occluded profile under each near arm using sampled fabric on each scanline.
for j,a in enumerate(idle):
 l,r=edges[j]
 body=cut(a,[(146,99),(211,99),*r,(272,542),(88,542),*l[::-1]])
 if j in (2,6):
  for y in range(111,319):
   b=body[y]
   if j==2:
    x=int(np.interp(y,[111,149,164,185,220,245,265,315],[166,163,163,168,165,159,155,157]))
    end=int(np.interp(y,*list(zip(*r))[::-1]))
    src=b[x-6:x-2,:3].mean(0) if y<236 else np.array([161,143,8])
    b[x:end,:3]=np.linspace(src,src*.8,end-x)
    b[x:end,3]=255;b[end,:]=[53,42,57,255]
   else:
    x=int(np.interp(y,[111,142,166,184,230,258,315],[190,189,184,181,184,188,188]))
    end=int(np.interp(y,*list(zip(*l))[::-1]))
    src=b[x+2:x+5,:3].mean(0) if y<236 else np.array([85,86,220])
    b[end:x,:3]=np.linspace(src*.8,src,x-end)
    b[end:x,3]=255;b[end,:]=[53,42,57,255]
  for y in range(238,319):
   row=body[y]
   lo,hi=np.where(row[:,3]>120)[0][[0,-1]]
   if j==2:hi=min(hi,int(np.interp(y,[238,256,277,319],[201,204,197,192])))
   else:lo=max(lo,int(np.interp(y,[238,256,277,319],[143,140,143,148])))
   row[:lo,3]=0;row[hi+1:,3]=0
   blend=min(1,(319-y)/19,(y-237)/6)
   col=np.array([164,146,4] if j==2 else [88,83,225])
   ramp=np.linspace(0,1,hi-lo+1)
   if j==6:ramp=1-ramp
   rgb=col*(1.04-.18*ramp[:,None]**2)
   row[lo:hi+1,:3]=row[lo:hi+1,:3]*(1-blend)+rgb*blend
   row[lo:hi+1,3]=255
   row[[lo,hi],:3]=[56,47,52]
 save(f'body{j}',body)
 # retain collar and neck, isolate head
 save(f'head{j}',cut(a,[(100,0),(260,0),(260,100),(100,100)])[0:100,115:245])
for k,(x,y,x1,y1) in enumerate([(141,120,129,194),(219,120,231,194)]):
 p=cut(idle[0],[(112,111),(141,114),(145,121),(145,170),(139,194),(136,202),(120,202),(117,193)] if not k else [(245,110),(219,113),(215,120),(215,168),(220,195),(224,202),(241,202),(243,191)])
 save(f'upper{k}',p[108:204,x-32:x+32])
 p=cut(idle[0],[(116,187),(140,187),(125,257),(103,257)] if not k else [(219,187),(243,187),(255,257),(236,257)])
 save(f'arm{k}',p[187:258,x1-32:x1+32])
 save(f'hand{k}',cut(idle[0],[(99,253),(125,253),(125,317),(99,317)] if not k else [(233,253),(261,253),(261,317),(233,317)])[251:319,(115,246)[k]-17:(115,246)[k]+17])
a=sheet('bow')[0]
save('bow0',cut(a,[(149,271),(164,270),(177,291),(178,311),(172,331),(166,334),(154,327),(150,310)])[266:336,134:182])
save('bow1',cut(a,[(192,270),(207,270),(207,306),(200,326),(190,334),(183,332),(179,309),(181,291)])[266:336,175:223])
save('wave',cut(sheet('wave')[0],[(110,58),(138,58),(138,79),(147,85),(139,104),(130,116),(117,117)])[55:120,104:150])
save('explain',cut(sheet('explain')[0],[(34,148),(82,148),(95,165),(92,175),(33,175)])[143:188,30:96])
for j,(x,y) in enumerate([(65,87),(41,86),(30,87),(0,0),(0,0),(0,0),(86,87),(78,86)]):
 if x:
  p=sheet('mouth')[j][y-7:y+7,x+108:x+122]
  mask=((p[:,:,1]<120)&(p[:,:,2]>100)).astype('uint8')*255
  n,labels,stats,_=c.connectedComponentsWithStats(mask)
  mask=(labels==1+np.argmax(stats[1:,4])).astype('uint8')*255
  save(f'mouth{j}',np.dstack((p,mask)))
# Head yaw extremes, excluding neckwear
for label in ('ref12','ref13'):
 for j,a in enumerate(sheet(label)):
  save(label+str(j),cut(a,[(110,0),(250,0),(250,100),(110,100)])[:100,115:245])
# Articulated panels of the shirt, waist and legs with common registration.
for j in range(8):
 path=root/f'body{j}.png'
 a=c.imread(str(path),-1)
 for label,l,r in [('shirt',99,183),('waist',183,237),('legs',237,478),('feet',478,543)]:
  save(label+str(j),a[l:r,100:260])
 path.unlink()

for k in (0,1):
 for label,x,y,r in [('upper',20+24*k,86,9),('arm',32,7,9),('arm',18+28*k,69,7)]:
  path=root/(label+str(k)+'.png')
  a=c.imread(str(path),-1)
  Y,X=np.indices(a.shape[:2])
  a[(((Y>y) if y>30 else (Y<y))&((X-x)**2+(Y-y)**2>r*r)),3]=0
  c.imwrite(str(path),a)
