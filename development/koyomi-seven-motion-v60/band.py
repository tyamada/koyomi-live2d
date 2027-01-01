"""Check a wider strip for displaced seams and full-body invariance."""
from movie import *
from pathlib import Path
import json
out={}
for enabled in (False,True):
    samples=[]
    for i in range(345):
        theta=round(angle(i),9)
        full,p=pose_panel(5,theta,enabled)
        if enabled:assert np.array_equal(full,pose_panel(5,theta,False)[0])
        y=cv.cvtColor(p[264:291,137:190],cv.COLOR_BGR2GRAY).astype('f')
        samples.append(np.abs(np.diff(y,axis=0)).mean(1))
    a=np.stack(samples)
    out['v60' if enabled else 'v59']=dict(mean=float(a.mean()),peak=float(a.max()),rows=a.mean(0).tolist())
print([(k,v['mean'],v['peak']) for k,v in out.items()])
Path('band.json').write_text(json.dumps(out,indent=2)+'\n')
