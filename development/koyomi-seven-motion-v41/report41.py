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
 r=rows(f'paced41-{i}.csv')
 effort=read(f'work41-{i}.json')
 key=[(v['case'],v['tick'],v['arm'],v['channels'],v['bend']) for v in r]
 assert key==identity and len(r)==2447
 stats=read(f'latency41-{i}.json')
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
with open('summary41.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('run policy ticks late_start late_ready max_start_ms max_ready_ms min_switch_ms max_switch_ms mesh_intervals pose_updates'.split())
 w.writerows(summary)
