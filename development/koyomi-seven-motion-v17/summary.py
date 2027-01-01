import csv,json,numpy as np,hashlib
from pathlib import Path
def digest(n):return hashlib.sha256(json.dumps(json.load(open('cache/%d.json'%n))['samples']).encode()).hexdigest()
nums=[int(x['mask']) for x in csv.DictReader(open('fix.csv'))]
if not Path('xyz.json').exists():
 Path('xyz.json').write_text(json.dumps([digest(n) for n in nums]));quit()
assert len(nums)==63 and [digest(n) for n in nums]==json.load(open('xyz.json'))
a=np.vstack([np.loadtxt('verified/%d.csv'%n,delimiter=',') for n in nums])
assert len(a)==63*172 and np.all(a[:,2]>.4) and not np.any(a[:,4:])
np.savetxt('mix-intervals.csv',a,delimiter=',',fmt=['%d','%d','%.15g','%d','%d','%d','%d'],header='mask,frame,gap_bound,depth,degenerate,unexpected,unconfirmed',comments='')
with open('mix-load.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('mask tick left com_x com_z cop_x cop_z'.split())
 for num in nums:
  q=json.load(open('cache/%d.json'%num))
  for k,r in enumerate(q['loads']):w.writerow([num,k,*r])
for name in ['raw','fix']:
 d=list(csv.DictReader(open(name+'.csv')))
 print(name,min(float(q['min_gap']) for q in d),sum(int(q['bad_ticks']) for q in d),min(float(q['min_left']) for q in d),max(float(q['max_left']) for q in d),min(float(q['margin']) for q in d))
print(a[:,2].min())
