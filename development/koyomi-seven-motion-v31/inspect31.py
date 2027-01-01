from pathlib import Path
import json,csv,numpy as np
prev=list(csv.DictReader(open('wrists30.csv')))
assert len(prev)==72
with open('wrists31.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['id','peak_velocity_change_v29','peak_velocity_change_v30','peak_velocity_change_v31','delta_vs29','delta_vs30','peak_tick_v31','v30_above_v29'])
 for i in range(72):
  assert int(prev[i]['id'])==i
  a,b=[float(prev[i]['peak_velocity_change_v'+v]) for v in ('29','30')]
  samples=np.asarray(json.loads((Path('finalposes')/f'{i}.json').read_bytes())['samples']).reshape(-1,36,7)
  wrist=samples[:,16,:3]
  assert np.array_equal(wrist,samples[:,15,3:6])
  speed=np.diff(wrist,axis=0)
  delta=np.linalg.norm(np.diff(speed,axis=0),axis=1)
  c=delta.max()
  w.writerow([i,a,b,c,c-a,c-b,int(delta.argmax()+1),int(b>a+1e-8)])
r=list(csv.reader(open('wrists31.csv')))[1:]
for j in [1,2,3]:print(max((float(x[j]),int(x[0])) for x in r))
for j in [4,5]:print('increase, decrease',sum(float(x[j])>1e-8 for x in r),sum(float(x[j])< -1e-8 for x in r))
assert len(r)==72 and all(max(float(x[4]),float(x[5]))<=1e-8 for x in r)
