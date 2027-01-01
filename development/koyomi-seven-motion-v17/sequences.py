from pathlib import Path
import json,csv,numpy as np
motions=json.load(open('volumes.json'))
tracks={}
for row in csv.DictReader(open('fix.csv')):
 mask=int(row['mask'])
 a=np.array(json.load(open('cache/%d.json'%mask))['samples'])
 assert np.allclose(a[0],a[-1],rtol=0,atol=1e-10)
 if mask.bit_count()==1:
  reference=np.asarray(list(motions.values())[mask.bit_length()-1]['samples'])
  err=np.max(abs(a[:len(reference)]-reference))
  print(mask,err)
  assert err<5.1e-7
 tracks[mask]=a[[0,-1]]
with open('sequences.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['request','mode','ordered_masks','boundary_delta_px'])
 for mask in range(1,128):
  ids=[(mask&120)|bit for bit in [1,2,4] if mask&bit] or [mask]
  delta=max([0.]+[np.max(abs(tracks[a][1]-tracks[b][0])) for a,b in zip(ids,ids[1:])])
  assert delta<1e-10
  w.writerow([mask,'parallel' if len(ids)==1 else 'sequential',' '.join(map(str,ids)),delta])
