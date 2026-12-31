from pathlib import Path
import cv2 as cv, numpy as np,csv,hashlib
root=Path(__file__).resolve().parent
seen=set()
rows=[]
for g,parts in [('hair','bangs side back clip'),('uniform','cardigan skirt ribbon socks shoes')]:
 for part in parts.split():
  for i in range(18):
   f=root/g/f'{part}-{i:02d}.png'
   if not f.exists(): print('missing',f.name);continue
   im=cv.imread(str(f))
   h,w=im.shape[:2]
   sha=hashlib.sha256(f.read_bytes()).hexdigest()
   assert sha not in seen
   seen.add(sha)
   fg=im.min(axis=2)<195
   for k in range(8):
    x,y=k%4,k//4
    tile=fg[y*h//2:(y+1)*h//2,x*w//4:(x+1)*w//4]
    mass=tile.mean()
    assert mass>.02
    border=tile[:,[0,-1]].mean()
    rows.append([g,f.name,k*45,w,h,round(mass,4),round(border,4),sha])
with (root/'検査.csv').open('w',encoding='utf-8-sig') as t:
 out=csv.writer(t,lineterminator='\n');out.writerow('工程 原画 角度 シート幅 シート高 有色部率 左右境界有色率 SHA256'.split());out.writerows(rows)
print(len(seen),len(rows),'boundary > 10%',sum(r[6]>.1 for r in rows))
# Ignore neutral grey rules and use chromatic foreground for boundary checks.
from collections import Counter
flags=[]
for g,file in sorted(set((r[0],r[1]) for r in rows)):
 im=cv.imread(str(root/g/file))
 h,w=im.shape[:2]
 mask=(np.ptp(im,axis=2)>38).astype('uint8')
 n,labels,stats,cent=cv.connectedComponentsWithStats(mask)
 people=[(int(x),int(y),int(b),int(t)) for x,y,b,t,s in stats[1:] if t>h*.20 and s>w*h*.003]
 counts=Counter((int((x+b/2)*4/w),int((y+t/2)*2/h)) for x,y,b,t in people)
 if len(counts)!=8 or len(people)!=8:flags.append((g,file,'components',len(people)))
 for k in range(1,4):
  if mask[:,w*k//4-1:w*k//4+1].mean()>.008:flags.append((g,file,'column',k))
 if mask[h//2-1:h//2+1,:].mean()>.008:flags.append((g,file,'row',1))
print('review',flags)
