"""Inspect the effect on adjacent frames in the posterior left ear window."""
import yaw, json
import numpy as np
from pathlib import Path
correct=yaw.posterior_light
report={}
for key,fn in [('without',lambda *args:None),('with',correct)]:
    yaw.posterior_light=fn
    frames=np.array([yaw.head(4,yaw.angle(i))[240:336,108:168] for i in range(345)],dtype='f')
    changes=np.abs(np.diff(frames,axis=0)).mean((1,2,3))
    active=np.array([abs(yaw.angle(i))<20 for i in range(345)])
    steps=active[:-1]|active[1:]
    report[key]=dict(average=float(changes[steps].mean()),maximum=float(changes[steps].max()),pairs=int(steps.sum()),peak_to=int(np.where(steps,changes,-1).argmax()+1))
print(report)
Path('temporal.json').write_text(json.dumps(report,indent=2)+'\n')
