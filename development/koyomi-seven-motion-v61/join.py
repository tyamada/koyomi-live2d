from movie import *
from pathlib import Path
import json,sys
def join(p):
    a=cv.cvtColor(p[276:279,137:190],cv.COLOR_BGR2GRAY)
    return cv.absdiff(a[0],a[2]).ravel()
def measure(frames):
    data=np.array([join(p) for p in frames])
    d=data.mean(1)
    return dict(frames=len(d),mean=float(d.mean()),peak=float(d.max()),first_peak=int(d.argmax()),affected=int(np.count_nonzero(d)),columns=[int(i+137) for i in np.where(data.any(0))[0]],max_pixel=int(data.max()))
def video(file):
    cap=cv.VideoCapture(file)
    for i in range(1093):
        ok,img=cap.read()
        assert ok
        yield img[762:1115,776:1140]
    cap.release()
def check(path):
    stream=video(path)
    return [measure(next(stream) for _ in range(345)),measure(stream)]
if __name__=='__main__':
    name=sys.argv[1]
    result={'before_encoding':measure(pose_panel(5,round(angle(i),9),name=='v61')[1] for i in range(345)),'normal_and_remainder':check('previous.mp4' if name=='v60' else 'koyomi-v61-turn.mp4')}
    print(result)
    Path('join-'+name+'.json').write_text(json.dumps(result,indent=2)+'\n')
