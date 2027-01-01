"""Check each repeated workload interval against the independent full scan."""
from parallel49 import setup
from verify42 import key,scanpair,Path,json
import csv
setup()
with open('cross49.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['case','intervals','different_results'])
 for i in range(96,102):
  rows=json.loads(Path(f'final49/{i}.json').read_bytes())['samples'][::4]
  points=list(map(key,rows))
  ref=list(csv.reader(open(f'checked/{i}.csv')))
  assert len(ref)==len(rows)-1
  for j,(a,b) in enumerate(zip(points,points[1:])):
   bad,hits,seams=scanpair((a,b))
   assert [bad,len(hits),seams]==list(map(int,ref[j][4:]))==[0,0,0]
  w.writerow([i,len(ref),0])
