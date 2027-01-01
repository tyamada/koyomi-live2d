"""Consecutive views of the central pass, from the actual decoded playback."""
from movie import *
import json
frames=[160,164,168,172,176,180,184]
sheet=Image.new('RGB',(1288,462),'#eff4f5')
d=ImageDraw.Draw(sheet)
result={}
for k,(name,file) in enumerate([('v59','previous.mp4'),('v60','koyomi-v60-turn.mp4')]):
    cap=cv.VideoCapture(file)
    frameset=[]
    for f in range(345):
        ok,img=cap.read()
        assert ok
        frameset.append(img[677+56:677+79,613+74:613+94].copy())
        if f in frames:
            x=12+181*frames.index(f)
            y=47+208*k
            d.text((x,10),f'F{f}   {angle(f):+.1f}°',font=font(18,6),fill='#126469')
            crop=img[762+129:762+253,776+168:776+290]
            sheet.paste(Image.fromarray(crop[:,:,::-1]).resize((174,176),Image.Resampling.BICUBIC),(x,y))
            d.text((x,y+176),name,font=font(17,6),fill='#126469')
    cap.release()
    arr=np.array(frameset,dtype='f')
    ref=cv.imread('exhale.png')[599:622,551:571]
    v=np.abs(np.diff(arr,axis=0)).mean((1,2,3))
    result[name]=dict(average=float(v.mean()),maximum=float(v.max()),to=int(v.argmax()+1),idle=[float(np.abs(arr[f]-ref).mean()) for f in [0,172,344]])
sheet.save('turn.png')
open('turn.json','w').write(json.dumps(result,indent=2)+'\n')
print(result)
