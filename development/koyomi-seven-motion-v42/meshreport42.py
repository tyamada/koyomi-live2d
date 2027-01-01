"""Summarize fresh per-interval results against the published v39 baseline."""
import hashlib,csv
from pathlib import Path
def read(f):
 with open(f) as h:return list(csv.reader(h))
base=read('mesh39.csv')[1:]
assert len(base)==176
out=[]
for i,r in enumerate(base):
 p=Path(f'checked/{i}.csv')
 z=read(p)
 assert int(r[0])==i and len(z)==int(r[2]) and len(z)*4==int(r[1])
 assert min(float(a[2]) for a in z)==float(r[3])
 assert hashlib.sha256(Path('final/%d.json'%i).read_bytes()).hexdigest()==r[4]
 for j,a in enumerate(z):
  assert list(map(int,a[:2]))==[i,j] and float(a[2])>.4 and list(map(int,a[4:]))==[0,0,0]
 out.append(r+[hashlib.sha256(p.read_bytes()).hexdigest()])
with open('mesh42.csv','w') as h:
 w=csv.writer(h,lineterminator='\n')
 w.writerow(['case','physical_intervals','mesh_intervals','lower_bound','pose_and_load_sha256','interval_records_sha256'])
 w.writerows(out)
print('verified',len(out),sum(int(x[1]) for x in out),sum(int(x[2]) for x in out))
