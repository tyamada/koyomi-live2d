import csv,json
from pathlib import Path
with open('balance49.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['version','run','worker0','worker1','worker2','worker3','total','min_over_max','min_percent'])
 for version in [48,49]:
  for i in range(1,6):
   src=Path('../koyomi-seven-motion-v48') if version==48 else Path('.')
   q=json.loads((src/f'work{version}-{i}.json').read_text())['poseUpdates']
   assert len(q)==4 and min(q)>0
   w.writerow([version,i,*q,sum(q),min(q)/max(q),100*min(q)/sum(q)])
