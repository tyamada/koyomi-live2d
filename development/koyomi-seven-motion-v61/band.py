from movie import *
from pathlib import Path
import json
out={}
for j in (5,6):
    out[j*45]={}
    l,r=necks[j]
    for enabled in (False,True):
        samples=[]
        for i in range(345):
            theta=round(angle(i),9)
            full,p=pose_panel(j,theta,enabled)
            if enabled:assert np.array_equal(full,pose_panel(j,theta,False)[0])
            y=cv.cvtColor(p[264:291,round((l+2)*2.8):round((r-2)*2.8)],cv.COLOR_BGR2GRAY).astype('f')
            samples.append([float(np.abs(y[12]-y[14]).mean()),float(np.abs(np.diff(y,axis=0)).mean())])
        out[j*45]['v61' if enabled else 'v60']=dict(join=np.mean(samples,0)[0],wide=np.mean(samples,0)[1])
print(out)
Path('band.json').write_text(json.dumps(out,indent=2)+'\n')
