import numpy as np,csv,json,hashlib
from pathlib import Path
cases=list(csv.DictReader(open('summary31.csv')))
assert len(cases)==72
prev=list(csv.DictReader(open('case-hashes.csv')))
records={}
for r in list(csv.reader(open('continuous18.csv')))[1:]:records.setdefault(int(r[0]),[]).append(r)
with open('intervals31.csv','w') as f,open('loads31.csv','w') as g,open('hashes31.csv','w') as h:
 w=csv.writer(f,lineterminator='\n');b=csv.writer(g,lineterminator='\n');d=csv.writer(h,lineterminator='\n')
 w.writerow('id frame lower_bound depth degenerate unexpected unconfirmed'.split())
 b.writerow('id tick left com_x com_z cop_x cop_z'.split())
 d.writerow(['id','sha256'])
 for i,row in enumerate(cases):
  n=int(row['end'])
  assert int(row['id'])==i and float(row['margin'])>=9.0136 and float(row['min_vertical'])>0
  path=Path('finalposes/%d.json'%i)
  q=json.loads(path.read_bytes());d.writerow([i,hashlib.sha256(path.read_bytes()).hexdigest()])
  x=np.array(q['samples']).reshape(-1,36,7)
  assert np.max(abs(x[0]-x[-1]))<1e-9 and len(x)==n+1
  assert np.ptp(x[:,[11,12,25,26]],axis=0).max()==0
  assert np.max(np.maximum(x[:,:,1],x[:,:,4])+x[:,:,6])<=532
  for k,l in enumerate(q['loads']):
   assert 0<l[0]<1 and -3<l[4]<38
   b.writerow([i,k,*l])
  if not int(row['events']):
   assert prev[i]['sha256']==hashlib.sha256(path.read_bytes()).hexdigest(),i
   z=records[i]
  else:
   z=list(csv.reader(open('verified31/%d.csv'%i)))
  assert len(z)==n//4
  for k,v in enumerate(z):
   assert int(v[0])==i and int(v[1])==k and float(v[2])>.4 and not any(map(int,v[4:]))
   w.writerow(v)
