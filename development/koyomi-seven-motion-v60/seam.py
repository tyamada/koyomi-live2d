"""Compare the luminance step at the neck join in decoded detail views."""
import cv2 as cv, numpy as np,json
from pathlib import Path
necks=json.load(open('art/neck.json'))
def scan(path):
    cap=cv.VideoCapture(path)
    data=[]
    for f in range(345):
        ok,frame=cap.read()
        assert ok
        steps=[]
        for j,(l,r) in enumerate(necks):
            x=14+j%4*572+190
            y=107+j//4*565+90
            lo=x+round((l+2)*364/130)
            hi=x+round((r-2)*364/130)
            # First row of the collar at 99*353/126 = 277.36.
            patch=cv.cvtColor(frame[y+276:y+279,lo:hi],cv.COLOR_BGR2GRAY)
            steps.append(float(cv.absdiff(patch[0],patch[2]).mean()))
        data.append(steps)
    cap.release()
    a=np.array(data)
    return dict(mean=float(a.mean()),means_by_angle=a.mean(0).tolist(),max_view_frame=float(a.max()),worst_frame_angle=[int(a.argmax()//8),int(a.argmax()%8)*45])
out=dict(v59=scan('previous.mp4'),v60=scan('koyomi-v60-turn.mp4'))
print(out)
Path('seam.json').write_text(json.dumps(out,indent=2)+'\n')
