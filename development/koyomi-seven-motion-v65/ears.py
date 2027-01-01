"""Measure the fixed reference windows in both decoded 60 fps passes."""
from movie import *
from pathlib import Path
import json
rects={2:(56,81,62,78),4:(60,84,89,104)}
raw=cv.imread('exhale.png')
results={}
sheet=Image.new('RGB',(1116,640),'#f1f5f6')
d=ImageDraw.Draw(sheet)
motion=Image.new('RGB',(1300,786),'#f1f5f6')
dm=ImageDraw.Draw(motion)
points=[160,164,168,172,176,180,184]
for idx,(name,path) in enumerate([('v64','previous.mp4'),('v65','koyomi-v65-turn.mp4')]):
    results[name]={}
    seq={j:[] for j in rects}
    cap=cv.VideoCapture(path)
    for f in range(1093):
        ok,img=cap.read()
        assert ok
        for k,(j,(t,b,l,r)) in enumerate(rects.items()):
            ox=41+j%4*572
            oy=112+j//4*565
            seq[j].append(img[oy+t:oy+b,ox+l:ox+r].copy())
            cx=70 if j==2 else 96
            if f==0:
                rx=j%4*362+115
                ry=j//4*543
                for col,source,xx,yy,tag in [(0,raw,rx,ry,'待機原画'),(idx+1,img,ox,oy,name)]:
                    x,y=111+334*col,61+288*k
                    d.text((x,14),tag,font=font(26,6),fill='#145966')
                    d.text((15,y+118),str(j*45)+'°',font=font(26,6),fill='#145966')
                    crop=source[yy+49:yy+85,xx+cx-20:xx+cx+20,::-1]
                    sheet.paste(Image.fromarray(crop).resize((308,277),Image.Resampling.BICUBIC),(x,y))
            if f in points:
                x,y=120+points.index(f)*168,50+(k*2+idx)*182
                dm.text((x,12),f'F{f} {angle(f):+.1f}°',font=font(17,6),fill='#145966')
                dm.text((19,y+50),f'{j*45}°\n{name}',font=font(22,6),fill='#145966')
                mx=204+j%4*572+round(cx*2.8)
                my=197+j//4*565
                crop=img[my+132:my+244,mx-52:mx+52,::-1]
                motion.paste(Image.fromarray(crop).resize((156,168),Image.Resampling.BICUBIC),(x,y))
    cap.release()
    for j,(t,b,l,r) in rects.items():
        x,y=j%4*362+115,j//4*543
        ref=raw[y+t:y+b,x+l:x+r]
        a=np.stack(seq[j]).astype('f')
        delta=np.abs(np.diff(a[:345],axis=0)).mean((1,2,3))
        results[name][j*45]=dict(idle=[float(np.abs(a[i]-ref).mean()) for i in [0,172,344,374,718,1062]],mean_step=float(delta.mean()),max_step=float(delta.max()),peak_to=int(delta.argmax()+1))
print(results)
sheet.save('ears.png')
motion.save('ear-turn.png')
Path('ears.json').write_text(json.dumps(results,indent=2)+'\n')
