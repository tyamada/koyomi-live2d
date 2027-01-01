from pathlib import Path
from movie import *
import yaw,json,sys
def audit():
    # Record the actual draw calls, not just the commanded yaw.
    draw=yaw.feature
    calls=[]
    def track(a,src,x,y,w):
        if src is not yaw.lips:calls.append((id(src),y))
        draw(a,src,x,y,w)
    yaw.feature=track
    tops=[];fixed=[]
    for f in range(345):
        row=[]
        for j in range(8):
            calls.clear()
            full,p=panel(j,f)
            assert len(calls)==2 and len(set(calls))==2
            assert all(y==56.5 for _,y in calls)
            row.append(int((full[:,:,0]<180).any(1).argmax()))
            if not f:fixed.append(full)
            assert np.array_equal(fixed[j][98:],full[98:])
            if f==344:assert np.array_equal(fixed[j],full)
        tops.append(row)
    assert not np.ptp(tops,axis=0).any()
    yaw.feature=draw
    return dict(frames=345,views=2760,crown_y=tops[0],fixed_from_row=98,
                single_placement_each_eye=True,idle_return=True)
def decode():
    for a in bodies:assert a[:, :95].min()>190 and a[:,265:].min()>190
    cap=cv.VideoCapture('koyomi-v52-turn.mp4')
    assert cap.get(5)==60
    tops=[];n=0;rows=[]
    while True:
        ok,a=cap.read()
        if not ok:break
        assert a.shape==(H,W,3)
        row=[];patches=[]
        for j in range(8):
            x=14+j%4*572;y=107+j//4*565
            p=a[y+5:y+548,x+7:x+177]
            row.append(int((p[:,:,0]<180).any(1).argmax()))
            assert min(p[:3].min(),p[-3:].min(),p[:,0].min(),p[:,-1].min())>190
            if n in (0,42,84,172,202,232,344):
                patches.append(cv.resize(a[y+90:y+443,x+190:x+554],(182,176),interpolation=cv.INTER_AREA))
        if patches:rows.append(np.hstack(patches))
        tops.append(row);n+=1
    assert n==1093
    cv.imwrite('sequence.png',np.vstack(rows))
    return dict(frames=n,views=8*n,crown_range_px=np.ptp(tops,axis=0).tolist(),edge_check=True)
kind=sys.argv[1]
result=audit() if kind=='source' else decode()
print(result)
Path(kind+'.json').write_text(json.dumps(result,indent=2)+'\n')
