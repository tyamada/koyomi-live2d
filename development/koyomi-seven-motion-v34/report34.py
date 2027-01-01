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
cont=raw('tested')
assert len(base)==40 and len(cases)==len(cont)==64
header='case gap pair tick left_min left_max support_margin vertical_min friction_max wrist_step load_step velocity_change change_tick'
save('prior34.csv',header,[r if r[1]!='ERROR' else [r[0],'ERROR',r[2]]+['']*10 for r in base])
save('stress34.csv',header,cases)
save('continuity34.csv','case input effective next_tick prefix_error prior_error after_error',cont)
assert len(read('hashes33.csv'))==72 and Path('summary34.csv').read_bytes()==Path('summary33.csv').read_bytes()
for row in read('hashes33.csv'):
 assert hashlib.sha256(Path('finalposes/'+row['id']+'.json').read_bytes()).hexdigest()==row['sha256']
assert len(read('sync-check.csv'))==63 and all(r['match']=='True' for r in read('sync-check.csv'))
old=read('base.csv');new=read('latency.csv')
assert len(old)==len(new)==138
for x,y in zip(old,new):
 assert x['case']==y['case'] and x['event']==y['event'] and y['first_change']=='1'
 for key in ['one_px','target_one_px']:assert int(y[key] or 999)<=int(x[key] or 999)
v30,v33,v34=[read('end%d.csv'%v)for v in (30,33,34)]
assert len(v30)==len(v33)==len(v34)==42
comparisons=[]
for x,y,z in zip(v30,v33,v34):
 assert x['case']==y['case']==z['case'] and y['tick']==z['tick']
 assert float(z['max_pose_diff'])==float(z['depth_offset'])==0
 a,b,c=[float(r['prior_tick_diff']) for r in (x,y,z)]
 comparisons.append([x['case'],a,b,c,c-a,c-b])
save('comparison34.csv','case v30 v33 v34 vs30 vs33',comparisons)
print('changed controls',*[sum(r[k]>1e-8 for r in comparisons)for k in (4,5)])
records=[]
for i,(r,x) in enumerate(zip(cases,cont)):
 assert int(r[0])==int(x[0])==i and float(r[1])>.4 and 0<float(r[4])<=float(r[5])<1 and min(float(r[6]),float(r[7]))>0
 assert x[2]==x[3] and max(float(x[4]),float(x[6]))<1e-8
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
save('mesh34.csv','case physical_intervals mesh_intervals lower_bound sha256',records)
print('verified',sum(r[1] for r in records),sum(r[2] for r in records))
