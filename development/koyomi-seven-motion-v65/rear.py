from movie import *
from pathlib import Path
import json
ref=cv.imread('exhale.png')[543:642,115:245]
def roi(a):return a[78:98,54:77].astype('f')
def summary(seq):
    d=np.stack([roi(pic) for pic in seq])
    diff=d-roi(ref)
    step=np.abs(np.diff(d[:345],axis=0)).mean((1,2,3))
    indices=[0,172,344,374,718,1062] if len(d)>345 else [0,172,344]
    return dict(central_frames=indices,errors=[float(np.abs(diff[i]).mean()) for i in indices],bias_bgr=diff[0].mean((0,1)).tolist(),mean_change=float(step.mean()),max_change=float(step.max()),peak_to=int(step.argmax()+1))
out={}
sheet=Image.new('RGB',(1090,590),'#f2f6f7')
d=ImageDraw.Draw(sheet)
def draw(col,name,a):
    x=20+355*col
    d.text((x,15),name,font=font(25,6),fill='#145566')
    sheet.paste(Image.fromarray(a[64:99,42:89,::-1]).resize((336,250),Image.Resampling.BICUBIC),(x,58))
    if col:
        err=np.abs(roi(a)-roi(ref)).mean(2)
        pix=np.clip(err/7,0,1)[:,:,None]
        image=np.rint((1-pix)*[248,245,230]+pix*[177,53,32]).astype('uint8')
        sheet.paste(Image.fromarray(image).resize((230,200),Image.Resampling.NEAREST),(x+52,335))
        d.text((x+52,543),f'平均色差   {err.mean():.3f}',font=font(23,6),fill='#155666')
draw(0,'待機原画',ref)
d.multiline_text((28,347),'背面・うなじ  180°\n\n下段は原画との色差です。\n濃い赤ほど差が大きく、\n7以上を同じ赤で示します。\n測定範囲は23×20画素です。',font=font(20,5),fill='#233646',spacing=8)
for col,(name,path) in enumerate([('v64','previous.mp4'),('v65','koyomi-v65-turn.mp4')],1):
    cap=cv.VideoCapture(path)
    pics=[]
    for i in range(1093):
        ok,a=cap.read()
        assert ok
        pics.append(a[677:776,41:171].copy())
    cap.release()
    draw(col,name,pics[0])
    out[name]=summary(pics)
    alt=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',path,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-']),dtype=np.uint8).reshape(1296,2304,3)
    out[name]['ffmpeg_rgb_error']=float(np.abs(roi(alt[677:776,41:171,::-1])-roi(ref)).mean())
    print(name,out[name])
sheet.save('rear.png')
frames=[panel(4,i)[0][:99,20:150].copy() for i in range(345)]
out['render']=summary(frames)
for p in frames:prepare_nape(p)
out['prepared_for_420']=summary(frames)
Path('rear.json').write_text(json.dumps(out,indent=2)+'\n')
