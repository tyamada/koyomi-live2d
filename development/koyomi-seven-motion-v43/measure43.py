"""Pass the 8-view sheet for pose 08. Requires sample43 and pose42 outputs."""
import sys
from pathlib import Path
path=Path(sys.argv.pop())
from render43 import *
import csv,hashlib
assert hashlib.sha256(path.read_bytes()).hexdigest()=='49a7af38d55bb16ef501ddbfffb60839f9d51f59e6884891c5683d5a065ba6f4'
ref=cv2.imread(str(path))
origins=[180.22,177.69,178.79,184.25,180.69,166.625,161.78,166.685]
markers=[(91.76,168.76),(92.84,168.41),(105.34,168.05),None,(263.79,168.16),(257.43,166.77),(230.08,166.36),(96.39,168.52)]
def mask(a):
 n,l,s,_=cv2.connectedComponentsWithStats((a.min(2)<224).astype('uint8'))
 return (l!=0)&(s[l,4]>30)
def score(a,b):return round(float(100*(a&b).sum()/(a|b).sum()),2)
rows=[]
old=json.load(open('pose42.json'))[200]
for j,ox in enumerate(origins):
 angle=j*45;th=np.radians(angle)
 img=ref[j//4*543:j//4*543+543,j%4*362:j%4*362+362]
 row=[angle]
 for x in [old,json.load(open('pose%d.json'%angle))[200]]:
  p=vv.key(x)[int(j==6)]
  y=render(p,181-ox,271.5,1,angle,362,543)[:,:,::-1]
  cut=np.s_[135:210,0:142] if j in (0,1,2,3,7) else np.s_[135:210,219:362]
  a,b=mask(img),mask(y)
  w=p[vv.owner==14][16:32].mean(0)
  wrist=np.array([ox+w[0]*np.cos(th)-w[2]*np.sin(th),w[1]])
  err=round(float(np.linalg.norm(wrist-markers[j])),3) if markers[j] else ''
  row+=[score(a,b),score(a[cut],b[cut]),*np.round(wrist,3),err]
  if angle==270:print('rightmost',np.where(a[145:191])[1].max(),np.where(b[145:191])[1].max())
 rows.append(row)
with open('iou43.csv','w') as f:
 writer=csv.writer(f,lineterminator='\n')
 writer.writerow(['degrees']+[n+str(v) for v in (42,43) for n in ['body','crop','wrist_x','wrist_y','error']])
 writer.writerows(rows)
