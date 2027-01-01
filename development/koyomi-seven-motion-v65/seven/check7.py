import cv2 as c,numpy as np,json
from motion import starts,frames
v=c.VideoCapture('koyomi-v65-seven.mp4')
assert v.get(c.CAP_PROP_FPS)==60
ids=[96,350,628,891,1016,1220,1368,1646,1948]
crowns=[];edges=[];steps=[];count=0;errors={};activity=[];rows=[]
ref=c.imread('exhale.png')[543+78:543+98,115+54:115+77].astype('f')
while True:
 ok,a=v.read()
 if not ok:break
 assert a.shape==(1296,3072,3)
 F=count;count+=1
 views=[a[112+j//4*565:655+j//4*565,27+j%4*764:389+j%4*764] for j in range(8)]
 if F==0:idle=np.stack(views)
 if F in starts+[s+f for s,f in zip(starts,frames)]+[2109]:
  steps.append([F,round(float(c.absdiff(np.vstack(views),np.vstack(idle)).mean()),5)])
 if F in (1136,1308,1480):errors[F]=float(abs(views[4][78:98,169:192]-ref).mean())
 if F in ids:
  rows.append(np.hstack([c.resize(k,(181,272),interpolation=c.INTER_AREA) for k in views]))
  activity.append([F,[int((c.absdiff(k,idle[j]).max(2)>18).sum()) for j,k in enumerate(views)]])
  c.imwrite('review%d.jpg'%F,c.resize(a,(1152,486),interpolation=c.INTER_AREA))
 blue=np.stack([k[:,:,0] for k in views])
 m=blue<180
 assert m.any((1,2)).all()
 if m[:,[0,-1]].any() or m[:,:,[0,-1]].any():edges.append(F)
 crowns.append(m.any(2).argmax(1))
assert count==2110 and not edges
c.imwrite('poses.png',np.vstack(rows))
out=dict(frames=count,views=count*8,edge_hits=edges,turn_crown_range=np.ptp(crowns[1136:1481],axis=0).tolist(),nape=errors,idle_mean_difference=steps,changed_pixels_above_18=activity)
json.dump(out,open('decoded-check.json','w'),indent=2)
print(str(out)[:600])
