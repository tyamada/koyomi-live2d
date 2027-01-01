import json, yaw, cv2 as cv, numpy as np
from pathlib import Path
regions=[(80,98,53,73),(78,98,53,74),(78,98,54,77),(75,98,48,70),(80,98,45,66)]
shade=yaw.shade_neck
ear=yaw.posterior_light
raw=cv.imread('exhale.png')
out={}
for j,(y,b,x,r) in enumerate(regions,2):
    sy,sx=j//4*543,j%4*362+115
    ref=raw[sy+y:sy+b,sx+x:sx+r].astype('f')
    data={}
    for key in ['unadjusted','adjusted']:
        yaw.shade_neck=shade if key=='adjusted' else lambda *args:None
        def window(i):
            return cv.resize(yaw.head(j,yaw.angle(i)),(130,99),interpolation=cv.INTER_AREA)[y:b,x:r].astype('f')
        frames=np.stack([window(i) for i in range(345)])
        if key=='unadjusted':
            yaw.posterior_light=lambda *args:None
            assert np.array_equal(frames[0],window(0))
            yaw.posterior_light=ear
        changes=np.abs(np.diff(frames,axis=0)).mean((1,2,3))
        data[key]=dict(idle=float(np.abs(ref-frames[0]).mean()),mean_step=float(changes.mean()),max_step=float(changes.max()),max_to=int(changes.argmax()+1))
    out[j*45]=data
Path('audit.json').write_text(json.dumps(out,indent=2)+'\n')
