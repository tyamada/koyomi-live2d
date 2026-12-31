import csv,math,numpy as np
from collections import defaultdict
def read(f):
 with open(f,encoding='utf-8-sig') as s:return list(csv.reader(s))
head,*rows=read('joints.csv')
by=defaultdict(list)
for r in rows:by[tuple(r[:3])].append(r)
assert len(by)==1296 and len(rows)==14769
stat=[]
for start in [6,11]:
 valid=[];bad=0
 for r in rows:
  x,y,contrast,_,err=r[start:start+5]
  if not x:r.append('未検出');continue
  d=float(err)
  assert abs(math.dist(list(map(float,r[4:6])),[float(x),float(y)])-d)<.01
  others=[math.dist([float(x),float(y)],list(map(float,q[4:6]))) for q in by[tuple(r[:3])] if q!=r]
  if d>10 and (min(others)<d*.62 or float(contrast)<145):
   r.append('対応保留');bad+=1
  else:
   r.append('位置要確認' if d>10 else '検出');valid.append(d)
 stat.append([len(valid),bad,len(rows)-bad-len(valid),sum(d>10 for d in valid),*np.round(np.percentile(valid,[50,95,100]),3)])
print(stat)
with open('checked.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(head+['v2判定','v3判定']);w.writerows(rows)
print('matched',sum(r[-1] in ['検出','位置要確認'] and r[-2] in ['検出','位置要確認'] for r in rows))
