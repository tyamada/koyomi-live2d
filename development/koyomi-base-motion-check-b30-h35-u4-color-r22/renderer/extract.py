import cv2 as c,numpy as np,os
from pathlib import Path
Z=Path(os.environ['Z'])
frames=[53,217,375,555,495,645,705,782,750]
def extract():
 keys={i:[] for i in frames}
 for n in range(4):
  cap=c.VideoCapture(str(Z/f'view-{n}.mp4'))
  for i in range(900):
   ok,a=cap.read();assert ok
   if i in keys:
    for x in [480,1440]:keys[i].append(a[195:974,x-260:x+260].copy())
  assert not cap.read()[0]
 for k,i in enumerate(frames,1):
  cells=[keys[i][n] for n in [0,2,4,6,1,7,5,3]]
  out=np.vstack([np.hstack(cells[:4]),np.hstack(cells[4:])])
  assert np.array_equal(out,c.imread(str(Z/f'keys/{k:02}-F{i:03}.png')))
  c.imwrite(f'v{k}.png',out)
if __name__=='__main__':extract()
