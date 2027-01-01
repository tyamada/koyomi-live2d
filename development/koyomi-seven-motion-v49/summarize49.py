"""Aggregate fresh measurements, using prior numeric results only for comparison."""
import csv,json,sys
from pathlib import Path
import numpy as np

def save(name,header,rows):
 with open(name,'w',newline='') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(header.split(','))
  w.writerows(rows)

def grouped(prefix):
 return sorted((r for j in range(4) for r in csv.reader(open(prefix+str(j)))),key=lambda r:int(r[0]))

def metrics(ref):
 prior=np.loadtxt(ref,delimiter=',',skiprows=1)
 rows=grouped('run')
 assert len(rows)==len(prior)==176
 names='left_min left_max cop_margin vertical_min friction wrist_step load_step wrist_delta'.split()
 labels=','.join(f'{n}_{v}' for n in names for v in (42,43,44,45,46,47,48,49))
 out=[]
 for i,r in enumerate(rows):
  assert int(r[0])==prior[i,0]==i and len(r)==13
  check=np.loadtxt(f'checked/{i}.csv',delimiter=',')
  assert len(check)==prior[i,1] and np.all(check[:,0]==i)
  assert np.array_equal(check[:,1],np.arange(len(check)))
  assert check[:,2].min()>=.4 and not check[:,4:].any()
  row=[i,len(check),check[:,2].min(),*check[:,4:].astype(int).sum(0)]
  for j,n in enumerate(names):
   a,b,d,e,f,g,h=prior[i,6+7*j:13+7*j]
   c=float(r[j+4])
   assert all((c-v)*(-1 if j in (0,2,3) else 1)<=1e-9 for v in (a,b,d,e,f,g,h)),(i,n,a,b,d,e,f,g,h,c)
   row.extend((a,b,d,e,f,g,h,c))
  out.append(row)
 save('regression49.csv','case,intervals,clearance,invalid,intersections,disconnected,'+labels,out)
 events=grouped('cont')
 assert len(events)==176 and all(int(r[0])==i and float(r[3])==float(r[5])==0 for i,r in enumerate(events))
 save('switch49.csv','case,events,effective,before,delta153,after154,initial',events)
 views=[]
 for v in 'base 0 45 90 135 160 165 180 225 270 315'.split():
  rows=list(csv.reader(open(f'check{v}.csv')))
  assert len(rows)==2 and all(float(r[4])>=.4 and not any(map(int,r[5:])) for r in rows)
  views+=rows
 save('views49.csv','motion,view,ticks,intervals,clearance,invalid,intersections,disconnected',views)
 print('mesh intervals',sum(r[1] for r in out),'minimum',min(r[2] for r in out))

def timing():
 rows=[]
 for i in range(1,6):
  work=json.loads(Path(f'work49-{i}.json').read_text())
  data=json.loads(Path(f'latency49-{i}.json').read_text())
  x,y=data['startDelay'],data['readyFromSchedule']
  rows.append([i,x['count'],x['overBudget'],y['overBudget'],x['max'],y['max'],sum(work['meshIntervals']),sum(work['poseUpdates'])])
 save('timing49.csv','run,count,late_start,late_ready,max_start_ms,max_ready_ms,mesh,motion',rows)

if __name__=='__main__':
 if sys.argv[1]=='timing':timing()
 else:metrics(sys.argv[1])
