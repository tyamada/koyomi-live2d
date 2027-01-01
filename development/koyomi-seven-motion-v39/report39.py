import csv,json,hashlib
from pathlib import Path
import numpy as np
def read(f,n):
 a=sorted(csv.reader(open(f)),key=lambda row:int(row[0]))
 assert len(a)==n and all(int(row[0])==i and 'ERROR' not in row for i,row in enumerate(a))
 return a
def save(f,header,rows):
 with open(f,'w') as h:
  w=csv.writer(h,lineterminator='\n');w.writerow(header.split());w.writerows(rows)
cols='case gap pair tick left_min left_max support_margin vertical_min friction_max wrist_step load_step velocity_change change_tick'
a=read('all39',176);b=read('cont2',176)
save('stress39.csv',cols,a)
save('continuity39.csv','case arms next_tick pre_error prior_error settled_error first_delta',b)
def previous(f):
 with open(f) as h:return list(csv.reader(h))[1:]
ref=previous('stress37.csv')
old=previous('legacy38.csv')
rows=[]
for j in (10,11):
 group=[]
 for i in range(32,64):
  n=i+64
  assert int(ref[i][0])==i and int(old[n][0])==n
  x,y,z=[float(r[j]) for r in (ref[i],old[n],a[n])]
  group.append([i,cols.split()[j],x,y,z,int(y>x+1e-9),int(z>x+1e-9),z-y])
 rows.extend(group)
 print(j,sum(r[5] for r in group),sum(r[6] for r in group),sum(r[7]>1e-9 for r in group),[max(r[k] for r in group) for k in (2,3,4)])
 assert sum(r[5] for r in group)==(30 if j==10 else 17) and not any(r[6] for r in group)
save('comparison39.csv','case metric planned37 stream38 stream39 regression38 regression39 delta39_38',rows)
out=[]
for i,(r,v) in enumerate(zip(a,b)):
 assert int(v[1])>=int(v[2]) and float(v[3])==float(v[5])==0
 assert float(r[1])>.4 and 0<float(r[4])<=float(r[5])<1 and float(r[6])>=9.04256 and float(r[7])>0
 assert float(r[8])<.012916 and float(r[9])<=2.1300975 and float(r[10])<.00794 and float(r[11])<.143682
 p=Path('final/%d.json'%i);q=json.loads(p.read_bytes());x=np.array(q['samples']).reshape(-1,36,7)
 assert np.isfinite(x).all() and np.ptp(x[:,[11,12,25,26]],axis=0).max()==0
 assert np.max(np.maximum(x[:,:,1],x[:,:,4])+x[:,:,6])<=532
 z=list(csv.reader(open('checked/%d.csv'%i)))
 assert len(z)*4+1==len(x)
 for k,row in enumerate(z):
  assert int(row[0])==i and int(row[1])==k and float(row[2])>.4 and not any(map(int,row[4:])),row
 out.append([i,len(x)-1,len(z),min(float(row[2])for row in z),hashlib.sha256(p.read_bytes()).hexdigest()])
save('mesh39.csv','case physical_intervals mesh_intervals lower_bound sha256',out)
print('intervals',sum(r[1] for r in out),sum(r[2] for r in out))
