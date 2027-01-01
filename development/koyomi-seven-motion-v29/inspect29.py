from pathlib import Path
import json,csv,numpy as np
with open('wrists29.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['id','peak_velocity_change_v28','peak_velocity_change_v29','peak_wrist_distance_px'])
 for i in range(72):
  def get(p):return np.asarray(json.loads((Path(p)/f'{i}.json').read_bytes())['samples'])[:,112:115]
  a,b=get('v28poses'),get('finalposes')
  def norm(q):return np.linalg.norm(q,axis=1).max()
  w.writerow([i,norm(np.diff(a,n=2,axis=0)),norm(np.diff(b,n=2,axis=0)),norm(a-b)])
r=list(csv.reader(open('wrists29.csv')))[1:]
for j in [1,2,3]:print(max((float(x[j]),x[0]) for x in r))
print('increased',sum(float(x[2])>float(x[1])+1e-8 for x in r))
