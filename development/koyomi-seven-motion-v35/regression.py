import json,hashlib,csv
from pathlib import Path
old=json.load(open('xyz.json'))
masks=[m for m in range(1,128) if (m&7) in [0,1,2,4]]
with open('sync-check.csv','w') as out:
 w=csv.writer(out,lineterminator='\n');w.writerow(['mask','samples','sha256','match'])
 for m,h in zip(masks,old,strict=True):
  samples=json.load(open('sync18/%d.json'%m))
  digest=hashlib.sha256(json.dumps(samples).encode()).hexdigest()
  w.writerow([m,len(samples),digest,h==digest])
  assert h==digest
