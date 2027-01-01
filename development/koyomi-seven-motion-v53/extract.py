"""Extract fixed body plates and measure the neck directly on exhale.png."""
from pathlib import Path
import cv2 as cv, numpy as np, json
p=Path('art')
p.mkdir(exist_ok=True)
s=cv.imread('exhale.png')
assert s.shape==(1086,1448,3)
neck=[]
for j in range(8):
    x,y=j%4*362,j//4*543
    strip=s[y+99:y+543,x+95:x+265]
    cv.imwrite(str(p/f'base{j}.png'),strip)
    xs=np.where(strip[0,:,0]<190)[0]-20
    neck.append([int(xs.min()),int(xs.max())])
(p/'neck.json').write_text(json.dumps(neck)+'\n')
