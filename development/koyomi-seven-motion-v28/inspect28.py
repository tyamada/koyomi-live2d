from pathlib import Path
import csv,json,numpy as np
rows=list(csv.DictReader(open('per-case28.csv')))
assert len(rows)==72
for k,m in [('margin',-1),('max_friction',1)]:
 s=[r for r in rows if m*(float(r[k+'_v27'])-float(r[k+'_v25']))>1e-8]
 print(k,len(s),[r['id'] for r in s])
 r=max(s,key=lambda r:m*(float(r[k+'_v27'])-float(r[k+'_v25'])))
 print(r['id'],[r[k+'_v'+str(v)] for v in (25,27,28)])
with open('depth-check28.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['id','max_trunk_z_px','max_step_change_px','max_wrist_diff_px','max_foot_diff_px','max_left_diff'])
 for path in sorted(Path('dump').glob('*.json')):
  i=int(path.stem)
  p=json.loads(path.read_text())[3]
  q=json.loads((Path('finalposes')/path.name).read_text())
  a=np.array(q['samples']).reshape(len(p),36,7)
  dz=a[:,0,2]-np.array([r['head'][2] for r in p])
  wrist=np.abs(a[:,16,:3]-np.array([r['Rw'] for r in p])).max()
  feet=max(np.abs(a[:,k,:3]-np.array([r[key] for r in p])).max() for k,key in [(11,'Ra'),(25,'La')])
  old=np.array([float(r['left']) for r in csv.DictReader(open('loads27.csv')) if int(r['id'])==i])
  err=np.abs(old-np.array(q['loads'])[:,0]).max()
  assert wrist==feet==err==0
  w.writerow([i,max(abs(dz)),max(abs(np.diff(dz))),wrist,feet,err])
