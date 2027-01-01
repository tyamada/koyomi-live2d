from movie import *
from pathlib import Path
import json
def analyze(pics):
    # 27-row primary band and 51-row surrounding band, identical horizontal limits.
    data=np.array([cv.cvtColor(p[252:303,126:182],cv.COLOR_BGR2GRAY) for p in pics],dtype='f')
    score={}
    for label,a in [('27',data[:,12:39]),('51',data)]:
        dif=np.abs(np.diff(a,axis=1)).mean(2)
        score[label]=dict(mean=float(dif.mean()),peak=float(dif.max()),row_mean=dif.mean(0).tolist(),normal=float(dif[:345].mean()),half=float(dif[374:1064].mean()) if len(data)>345 else None)
    return score
def decoded(path):
    cap=cv.VideoCapture(path)
    for i in range(1093):
        ok,a=cap.read()
        assert ok
        yield a[762:1115,1348:1712]
    cap.release()
if __name__=='__main__':
    out={}
    for enabled,label in enumerate(['v62','v63']):
        seq=[]
        for f in range(345):
            th=round(angle(f),9)
            full,p=pose_panel(6,th,bool(enabled))
            if enabled:
                old,detail=pose_panel(6,th,False)
                assert np.array_equal(full,old) and np.array_equal(p[271:],detail[271:])
            seq.append(p)
        out[label]=dict(source=analyze(seq))
        print(label,[(k,v['mean'],v['peak']) for k,v in out[label]['source'].items()],flush=True)
    for name,path in [('v62','previous.mp4'),('v63','koyomi-v63-turn.mp4')]:
        out[name]['encoded']=analyze(decoded(path))
        print(name,[(k,v['mean'],v['peak']) for k,v in out[name]['encoded'].items()])
    Path('wide.json').write_text(json.dumps(out,indent=2)+'\n')
