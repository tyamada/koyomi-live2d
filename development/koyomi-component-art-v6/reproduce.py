"""Re-render selected cells to memory for byte comparison against the delivery."""
from anchored import reg as anchored
from default6 import reg as regular
from pick import *
from palette import calibrate
from vividcolor import calibrate as vivid_color
from vivid import reg as vibrant
from fit2 import reg as original
import re,tempfile
for p,i,a,srcname,m,dest in json.loads(Path('selection.json').read_text()):
 k=(p,i,a);stage=m.split('-')[3].split('art')[0]
 z=next(v for v in opts[k] if v['src']==srcname)
 if stage.startswith('t'):
  r,h=(stage.lstrip('twva')+'h0').split('h')[:2]
  data=(anchored if stage.startswith("ta") else vibrant if stage.startswith('tv') else reg)(k,z,refine=int(r),height=float(h)) if stage.startswith(("tw","tv","ta")) else regular(k,z,refine=int(r))
 else:
  data=original(k,z,refine={'r':1,'s2':2,'':0}[stage])
 for _ in range(m.count('-col')):
  with tempfile.TemporaryDirectory() as tmp:
   f=Path(tmp)/'uncalibrated.png';f.write_bytes(data)
   data=(vivid_color if stage.startswith(("tv","ta")) else calibrate)(k,{'path':str(f)})
 assert data==Path(dest).read_bytes(),dest
 print(dest)
