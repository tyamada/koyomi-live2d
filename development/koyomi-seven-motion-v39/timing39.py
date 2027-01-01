from pathlib import Path
import csv,json
def read(f):
 with open(f) as h:return list(csv.DictReader(h))
old=[read(f+'.csv') for f in ('concurrent38','captureload38','paced38')]
new=[read('paced39-%d.csv'%i) for i in range(1,4)]
period=1000/120
with open('deadlines39.csv','w') as h:
 w=csv.writer(h,lineterminator='\n')
 w.writerow('round case tick wake38_ms ready38_ms wake39_ms ready39_ms'.split())
 n=0
 for i,(a,b) in enumerate(zip(old,new),1):
  assert len(a)==len(b)==2447
  for x,y in zip(a,b):
   assert all(x[k]==y[k] for k in ('case','tick','arm','channels'))
   if float(x['wake_ms'])>period:
    n+=1
    w.writerow([i,x['case'],x['tick'],x['wake_ms'],x['ready_ms'],y['wake_ms'],y['ready_ms']])
 assert n==5
for i in [1,2,3]:
 q=json.loads(Path('latency39-%d.json'%i).read_text())
 print(i,*[(k,round(q[k]['max'],4),q[k]['overBudget']) for k in ['startDelay','pacedCPU','readyFromSchedule','nextPoseFromReceipt']],q['completionFromReceipt'])
