"""Check both sides through normal speed, half speed and all holds."""
import json,cv2 as cv,numpy as np
from pathlib import Path
from movie import *
def measure(data):
    m=data.mean(1)
    return dict(mean=float(m.mean()),peak=float(m.max()),max_pixel=int(data.max()),affected=np.flatnonzero(m).tolist())
def patch(p,j):
    l,r=necks[j]
    strip=cv.cvtColor(p[264:291,round((l+2)*2.8):round((r-2)*2.8)],cv.COLOR_BGR2GRAY).astype(float)
    return np.abs(strip[12]-strip[14]),np.abs(np.diff(strip,axis=0)).mean(1)
out={}
for version,file in [('v60','previous.mp4'),('v61','koyomi-v61-turn.mp4')]:
    cap=cv.VideoCapture(file)
    seq={5:[],6:[]}
    for f in range(1093):
        ok,img=cap.read()
        assert ok
        for j in seq:
            x=204+(j%4)*572
            seq[j].append(patch(img[762:1115,x:x+364],j))
    cap.release()
    out[version]={}
    for j in seq:
        a,w=[np.stack(values) for values in zip(*seq[j])]
        out[version][str(j*45)]=dict(normal=measure(a[:345]),half=measure(a[374:1064]),all=measure(a),wide_mean=float(w.mean()),wide_peak=float(w.max()))
        print(version,j,a[:345].mean(),a[374:1064].mean(),a.mean(),sum(a.max(1)>0),w.mean())
assert out['v60']['225']['normal']['affected']==[164,168,*range(204,250)]
Path('join-check.json').write_text(json.dumps(out,indent=2)+'\n')
