"""Compare oblique ear motion and the side collar before encoding."""
import yaw, movie, json
import cv2 as cv,numpy as np
from pathlib import Path
ref=cv.imread('exhale.png')[543+56:543+79,477+74:477+94]
old=yaw.oblique_ear
rim=yaw.align_rim
out={}
for name,fn in [('before',lambda *a:None),('after',old)]:
    yaw.oblique_ear=fn
    yaw.align_rim=rim if name=="after" else lambda *args:None
    seq=np.stack([cv.resize(yaw.head(5,yaw.angle(i)),(130,99),interpolation=cv.INTER_AREA)[56:79,74:94] for i in range(345)]).astype('f')
    delta=np.abs(np.diff(seq,axis=0)).mean((1,2,3))
    out[name]=dict(idle=float(np.abs(ref-seq[0]).mean()),mean_step=float(delta.mean()),peak_step=float(delta.max()),peak_to=int(delta.argmax()+1))
yaw.oblique_ear=old
a=yaw.head(2,0)
body=movie.bodies[2][:27,20:150]
p=cv.resize(np.vstack([a,cv.resize(body,(520,108),interpolation=cv.INTER_CUBIC)]),(364,353),interpolation=cv.INTER_AREA)
def step(pic):
    y=cv.cvtColor(pic,cv.COLOR_BGR2GRAY)[:,round(53*2.8):round(72*2.8)]
    return float(cv.absdiff(y[276],y[278]).mean())
out['side_join_idle']=[step(p),step(movie.panel(2,0)[1])]
print(out)
Path('motion_check.json').write_text(json.dumps(out,indent=2)+'\n')
