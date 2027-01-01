from pathlib import Path
import json,csv,sys
def read(f):
 return json.loads(Path(f).read_text())
def rows(f):
 with open(f) as h:return list(csv.DictReader(h))
period=1000/120
summary=[]
identity=[(v['case'],v['tick'],v['arm'],v['channels'],v['bend']) for v in rows('paced40-0.csv')]
for i in map(int,sys.argv[1:]):
 r=rows(f'paced42-{i}.csv')
 effort=read(f'work42-{i}.json')
 key=[(v['case'],v['tick'],v['arm'],v['channels'],v['bend']) for v in r]
 assert key==identity and len(r)==2447
 stats=read(f'latency42-{i}.json')
 m,a=effort['meshIntervals'],effort['poseUpdates']
 assert len(m)==6 and len(a)==4 and min(m+a)>0
 x,y=([float(v[k])for v in r] for k in ['wake_ms','ready_ms'])
 completion=[]
 for j in [25,27,36,47]:
  s=[v for v in r if int(v['case'])==j]
  k=max(n for n,v in enumerate(s) if v['arm'])
  completion.append(154*period+float(s[k+154]['ready_ms'])-float(s[k]['wake_ms']))
 assert completion==[z[1] for z in stats['completionFromReceipt']]
 summary.append([i,effort['mode'],len(x),sum(t>period for t in x),sum(t>period for t in y),max(x),max(y),min(completion),max(completion),sum(m),sum(a)])
 print(*summary[-1])
with open('summary42.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('run policy ticks late_start late_ready max_start_ms max_ready_ms min_switch_ms max_switch_ms mesh_intervals pose_updates'.split())
 w.writerows(summary)
# v40's normal priority measurement is the historical reference, not the
# mean of the throttled v40 passes. Run 1 is a separate calibration.
baseline=rows('summary40.csv')[0]
assert baseline['policy']=='normal' and int(baseline['ticks'])==2447
ref=[int(baseline[k]) for k in ('mesh_intervals','pose_updates')]
prior=rows('summary41.csv')[-3:]
assert [v['run'] for v in prior]==['4','5','6']
final=[row for row in summary if row[1]=='cadence']
if final:
 with open('throughput42.csv','w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(['version','run','mesh_intervals','pose_updates','mesh_percent','pose_percent','late_start','late_ready'])
  for v in prior:
   x,y=int(v['mesh_intervals']),int(v['pose_updates'])
   w.writerow([41,v['run'],x,y,x*100/ref[0],y*100/ref[1],v['late_start'],v['late_ready']])
  for v in final:
   x,y=v[-2:]
   w.writerow([42,v[0],x,y,x*100/ref[0],y*100/ref[1],v[3],v[4]])
 print('minimum',min(v[-2] for v in final),min(v[-1] for v in final),'missed',sum(v[3] for v in final),sum(v[4] for v in final))
