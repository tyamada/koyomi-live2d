import csv, hashlib, json
from pathlib import Path
import numpy as np
def read(fn):
 with open(fn) as f:return list(csv.DictReader(f))
def raw(fn):
 with open(fn) as f:return sorted(csv.reader(f),key=lambda r:int(r[0]))
def save(fn,cols,rows):
 with open(fn,'w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(cols.split())
  w.writerows(rows)
cases=raw('finalstress')
base=raw('beforelog')
cont=raw('finaltest')
assert len(base)==len(cases)==len(cont)==64
header='case gap pair tick left_min left_max support_margin vertical_min friction_max wrist_step load_step velocity_change change_tick'
save('stress37.csv',header,cases)
save('baseline36.csv',header,base)
save('continuity37.csv','case effective next_tick prefix_error prior_error after_error known_prefixes',cont)
for name in ('hashes33','mesh35'):
 rows=read(name+'.csv')
 assert len(rows)==(72 if name=='hashes33' else 64)
 for row in rows:
  fn='legacy/'+row['case'] if name=='mesh35' else 'finalposes/'+row['id']
  assert hashlib.sha256(Path(fn+'.json').read_bytes()).hexdigest()==row['sha256']
assert Path('summary37.csv').read_bytes()==Path('summary35.csv').read_bytes()
records=[]
for i,(r,x) in enumerate(zip(cases,cont)):
 assert int(r[0])==int(x[0])==i and float(r[1])>.4 and 0<float(r[4])<=float(r[5])<1 and min(float(r[6]),float(r[7]))>0
 assert x[1]==x[2] and max(map(float,x[3:6]))<1e-8
 path=Path('fixes/%d.json'%i)
 q=json.loads(path.read_bytes())
 a=np.asarray(q['samples']).reshape(-1,36,7)
 assert np.isfinite(a).all() and np.ptp(a[:,[11,12,25,26]],axis=0).max()==0
 assert np.max(np.maximum(a[:,:,1],a[:,:,4])+a[:,:,6])<=532
 assert all(0<l[0]<1 and -3<l[4]<38 for l in q['loads'])
 z=raw('checks/%d.csv'%i)
 assert len(z)*4+1==len(a)
 for j,k in enumerate(z):
  assert int(k[0])==i and int(k[1])==j and float(k[2])>.4 and not any(map(int,k[4:]))
 records.append([i,len(a)-1,len(z),min(float(k[2])for k in z),hashlib.sha256(path.read_bytes()).hexdigest()])
save('mesh37.csv','case physical_intervals mesh_intervals lower_bound sha256',records)
print('verified',sum(r[1] for r in records),sum(r[2] for r in records))
for start in (0,32):
 for batch in (base,cases):
  a=np.array([[float(row[j]) for j in (6,8,9,10,11)] for row in batch[start:start+32]])
  print(start,a[:,0].min(),a[:,1:].max(0),sum(a[:,0]<9.04256),sum(a[:,1]>.012916),sum(a[:,2]>2.1300975))
 assert a[:,0].min()>=9.04256 and np.all(a[:,1:].max(0)<=[.012916,2.1300975,.00892214,.143682])
# Regression against the same inputs in v35 and v36.
old=read('stress36.csv')
changes=[]
for i,(a,b,c) in enumerate(zip(base,old,cases,strict=True)):
 assert int(a[0])==int(b['case'])==int(c[0])==i
 row=[i,'validation' if i>=32 else 'development']
 for col,sign in [(4,-1),(5,1),(6,-1),(7,-1),(8,1),(9,1),(10,1),(11,1)]:
  prev=float(b[header.split()[col]])
  value=float(c[col])
  assert sign*(value-prev)<=1e-9,(i,col,value,prev)
  if col>=10:
   ref=float(a[col])
   assert value<=ref+1e-9
   row.extend([ref,prev,value,prev-ref>1e-9,value-ref])
 changes.append(row)
save('comparison37.csv','case group load_step_v35 load_step_v36 load_step_v37 load_target load_vs_v35 velocity_change_v35 velocity_change_v36 velocity_change_v37 wrist_target wrist_vs_v35',changes)
for j,count in [(5,17),(10,4)]:
 rows=[row for row in changes[32:] if row[j]]
 assert len(rows)==count
 print([row[0] for row in rows],*[max(row[k] for row in rows) for k in range(j-3,j)])
