from projection import frames,ids,strength,correct,np,csv,Path,json,raw
from run import crossings,areas
import struct
faces=[];pos=0
while pos<len(raw):
 n,m=struct.unpack_from('<II',raw,pos);pos+=8+24*n
 faces.append(np.frombuffer(raw,'<u2',3*m,pos).astype(np.int32).reshape(-1,3));pos+=6*m
with open('angles.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['degrees','samples','crossings','min_area','max_sole_drift'])
 for angle in range(225,271,5):
  hits=0;minimum=1.;drift=0.
  for k,i in enumerate(ids):
   v=frames[i];a=correct(v,strength[k],angle)
   hits+=crossings(a,faces[i]);minimum=min(minimum,areas(a,faces[i]).min())
   drift=max(drift,np.abs(a-v)[v[:,1]>=480].max())
  w.writerow([angle,len(ids),hits,minimum,drift])
  assert hits==0 and minimum>0 and drift==0
