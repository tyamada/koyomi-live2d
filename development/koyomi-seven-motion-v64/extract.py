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
    xs=np.where(strip[0,:,0]<190)[0]-20
    neck.append([int(xs.min()),int(xs.max())])
    # Remove the old fixed chin shadow below the cut. Keep the collar and outline.
    lo,hi=neck[-1]
    for iy in range(9):
        for ix in range(lo+2,hi-1):
            b,g,r=map(int,strip[iy,ix+20])
            if j in (0,1,7) and r>210 and r>b+24:
                weight=min(1,(ix-lo-1)/2,(hi-ix-1)/2,max(0,(9-iy)/5))
                strip[iy,ix+20]=np.rint(np.array([b,g,r])*(1-weight)+np.array([192,215,251])*weight)
    cv.imwrite(str(p/f'base{j}.png'),strip)
(p/'neck.json').write_text(json.dumps(neck))
# Include helix, lobe and the transition into the posterior skull contour.
cv.imwrite(str(p/'posterior.png'),s[543+50:543+92,115+20:115+54])
for j in range(2,7):
    x,y=j%4*362+115,j//4*543
    cv.imwrite(str(p/f'nape{j}.png'),s[y+68:y+99,x+36:x+88])
# Back oblique view, include the skin on both sides of the ear.
cv.imwrite(str(p/'oblique.png'),s[543+50:543+85,477+69:477+96])
cv.imwrite(str(p/'rim.png'),s[543+40:543+94,477+77:477+105])
# Native ear colours in the 135° and 270° breathing reference views.
for j,left in [(3,29),(6,35)]:
    x,y=j%4*362+115+left,j//4*543
    cv.imwrite(str(p/f'ear{j}.png'),s[y+46:y+89,x:x+36])
# Separate native windows for the 90-degree view and screen-right posterior ear.
cv.imwrite(str(p/'ear2.png'),s[46:89,839+51:839+87])
cv.imwrite(str(p/'rear-right.png'),s[543+50:543+92,115+76:115+110])
