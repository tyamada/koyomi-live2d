from pathlib import Path
import json,csv,math,numpy as np,cv2 as cv
root=Path(__file__).resolve().parent
def read(f):
 with f.open() as s:return list(csv.DictReader(s))
data=json.loads((root/'skeleton.json').read_text())
assert data==json.loads((root/'model.js').read_text()[12:-2])
v1=root.parent/'koyomi-base-motion-skeleton-v1'
src=root.parent/'koyomi-base-motion-art-v2'
refs={(int(r['pose']),int(r['deg']),r['joint']):r for r in read(v1/'joints.csv') if r['x']}
errs=[];bones=[];rows=[];mid=[];used=set()
for p in data['poses']:
 i=p['id'];img=cv.imread(str(src/f'art/{i:02}.png'))
 assert img.shape==(1086,1448,3)
 for k,v in enumerate(p['views']):
  z=v['xyz'];u=p['views'][(k+1)%8]['xyz'];t=k*math.pi/4
  for n,(m,d) in data['edges'].items():
   for pos in [z,p['common']]:
    bones.append(abs(math.dist(pos[n],pos[m])-d))
   mid.append(np.linalg.norm(np.subtract(z[n],z[m])+np.subtract(u[n],u[m]))/(2*d))
  for n,point in v['points'].items():
   was=n.swapcase() if i==6 and k==7 and n in 'Aa' else n
   key=(i,k*45,was);r=refs[key];used.add(key)
   assert [float(r[c]) for c in 'xy']==point
   def dist(pos,scale,origin):
    x,y,z0=pos[n];return math.dist([origin[0]+scale*(x*math.cos(t)-z0*math.sin(t)),origin[1]-scale*y],point)
   e=[float(r['error_px']),dist(p['common'],v['rawScale'],v['rawOrigin']),dist(z,v['scale'],v['origin'])]
   errs.append(e);rows.append([i,k*45,was,n,*e])
assert set(refs)==used and len(errs)==1677 and max(bones)<1e-5 and min(mid)>0.01
a=np.array(errs);mask=a[:,0]>25
assert mask.sum()==40 and a[:,2].max()<=25
for name,filt in [('all.csv',lambda e:True),('targets.csv',lambda e:e>25)]:
 expected={(i,k,n):e for i,k,m,n,*e in rows if filt(e[0])}
 tab=read(root/name)
 assert len(tab)==len(expected)
 for r in tab:assert np.allclose(expected.pop((int(r['pose']),int(r['deg']),r['joint'])),[float(r[c]) for c in ('v1_px','common_px','v2_px')],atol=1e-5)
with (root/'increases.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('pose deg v1_joint joint v1_px common_px v2_px'.split());w.writerows([r for r in rows if r[-1]>r[-3]])
print('length max error',max(bones),'min midpoint ratio',min(mid))
for block in (a,a[mask]):
 print(len(block),np.percentile(block,[50,95,100],axis=0),np.sum(block>25,0),sum(block[:,2]>block[:,0]),max(block[:,2]-block[:,0]))
assert np.all(a[:,2]<=a[:,0])
