import csv,hashlib,sys
from pathlib import Path
def rows(f):
 with open(f) as h:return list(csv.reader(h))
def ordered(f):
 return sorted(rows(f),key=lambda r:int(r[0]))
ref=rows('mesh39.csv')[1:]
assert len(ref)==176
assert ordered('all40')==rows('stress39.csv')[1:]
assert ordered('cont40')==rows('continuity39.csv')[1:]
out=[]
for i,entry in enumerate(ref):
 assert i==int(entry[0])
 digest=hashlib.sha256(Path(f'final/{i}.json').read_bytes()).hexdigest()
 assert entry[4]==digest,i
 if 'mesh' in sys.argv:
  tests=rows(f'checked/{i}.csv')
  assert len(tests)==int(entry[2]) and min(float(v[2]) for v in tests)==float(entry[3])
  for j,v in enumerate(tests):
   assert [int(v[0]),int(v[1])]==[i,j] and not any(map(int,v[4:]))
 out.append([i,digest])
with open('regression40.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['case','pose_and_load_sha256'])
 w.writerows(out)
