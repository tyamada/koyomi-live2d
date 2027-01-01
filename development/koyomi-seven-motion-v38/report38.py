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
a=read('all38',48);b=read('cont',48);old=read('oldtime',24)
save('stress38.csv',cols,a)
save('legacy38.csv',cols,read('back',128))
save('continuity38.csv','case arms next_tick pre_error prior_error settled_error first_delta',b)
save('baseline38.csv','case count prepare_ms first_pose_ms status',old)
out=[]
for i,(r,v) in enumerate(zip(a,b)):
 assert v[1]==v[2] and float(v[3])==float(v[5])==0
 assert float(r[1])>.4 and 0<float(r[4])<=float(r[5])<1 and float(r[6])>=9.04256 and float(r[7])>0
 assert float(r[8])<.012916 and float(r[9])<=2.1300975 and float(r[10])<.00794 and float(r[11])<.143682
 p=Path('fixes/%d.json'%i);q=json.loads(p.read_bytes());x=np.array(q['samples']).reshape(-1,36,7)
 assert np.isfinite(x).all() and np.ptp(x[:,[11,12,25,26]],axis=0).max()==0
 assert np.max(np.maximum(x[:,:,1],x[:,:,4])+x[:,:,6])<=532
 z=list(csv.reader(open('verified38/%d.csv'%i)))
 assert len(z)*4+1==len(x)
 for k,row in enumerate(z):
  assert int(row[0])==i and int(row[1])==k and float(row[2])>.4 and not any(map(int,row[4:])),row
 out.append([i,len(x)-1,len(z),min(float(row[2])for row in z),hashlib.sha256(p.read_bytes()).hexdigest()])
save('mesh38.csv','case physical_intervals mesh_intervals lower_bound sha256',out)
print('intervals',sum(r[1] for r in out),sum(r[2] for r in out))
