import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]);count=0;rows=[]
while True:
 ok,a=c.read()
 if not ok:break
 for j in range(8):
  x=j%4*362;y=90+j//4*554
  im=a[y:y+543,x:x+362].min(2)<242;im[:40,:75]=0
  _,_,st,_=cv2.connectedComponentsWithStats(im.astype('uint8'))
  comps=sorted(st[1:].tolist(),key=lambda s:-s[4])
  for z in comps[1:]:
   if z[4]>=4:rows.append((count,j,*z))
 count+=1
print(count,len(rows),len(set(r[:2] for r in rows)),sorted(rows,key=lambda r:-r[-1])[:4])
assert count==950 and not rows
