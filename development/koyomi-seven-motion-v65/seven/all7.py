from render import *
from movie import pose_panel,prepare_nape,font
from PIL import Image, ImageDraw
from functools import lru_cache
import subprocess,json
names=['あいさつ','説明','お礼','左右の重心移動','顔の左右往復','口の開閉','呼吸']
labels=['右手と肩','手のひらと前腕','両手と太もも','腰と膝','顔と首','口元','胸と肩']
peaks=[96,350,628,891,1016,1220,1368,1646,1948]
# Premultiply from the white-backed v65 head without drawing a second face.
@lru_cache(24)
def skull(j,t):
    a=pose_panel(j,round(45*t,9))[0][:99,20:150].astype('f')
    alpha=np.clip((255-a.min(2))*5,0,255)
    return np.pad(np.dstack((np.maximum(a-(255-alpha[:,:,None]),0),alpha)).astype('uint8'),((0,1),(0,0),(0,0)))
def body(i,u,j):
    # Use the same neutral head for all motions, including the start and end of yaw.
    art['head'+str(j)]=skull(j,u if i==4 else 0)
    return view(i,u,j)
def crop(a,i,j):
    x,y,size=[([100,101,117,172,256,260,235,163][j],143,202),([94,95,110,130,267,267,235,130][j],193,194),(180-round(44*sin(j*pi/4)),256,190),(180,308,218),(180,62,124),(180-round(25*sin(j*pi/4)),77,90),(180,143,180)][i]
    l=max(0,min(362-size,x-size//2));top=y-size//2
    return c.resize(a[top:top+size,l:l+size],(328,328),interpolation=c.INTER_CUBIC)
@lru_cache(7)
def layout(i):
    a=Image.new('RGB',(3072,1296),'#e7eff1');d=ImageDraw.Draw(a)
    def txt(x,y,t,n,col,w=5):d.text((x,y),t,font=font(n,w),fill=col)
    d.rectangle((0,0,3071,91),'#102b40')
    txt(32,19,'小坂こよみ   /   素体の7動作',32,'white',6)
    txt(492,29,'原画着色版   v65',22,'#92e3d7')
    txt(1140,17,f'0{i+1}   {names[i]}',37,'white',6)
    txt(1820,28,'拡大   '+labels[i],23,'#92e3d7')
    for j in range(8):
        x=14+j%4*764;y=107+j//4*565
        d.rounded_rectangle((x,y,x+750,y+552),16,'white')
        txt(x+399,y+33,str(45*j)+'°',34,'#136663',6)
        txt(x+520,y+43,['正面','斜め前','側面','斜め後ろ','背面','斜め後ろ','側面','斜め前'][j],22,'#496576')
        d.line((x+387,y+30,x+387,y+520),'#d6e4e6',2)
        txt(x+402,y+480,labels[i],19,'#496576')
    for k,n in enumerate(names):
        x=20+435*k
        d.rectangle((x,1241,x+414,1245),'#c5d8dc')
        txt(x,1252,'0%d   %s'%(k+1,n),21,'#006659' if k==i else '#617b88',6)
    return c.cvtColor(np.array(a),c.COLOR_RGB2BGR)
def frame(F):
    i=max(k for k,s in enumerate(starts) if s<=F)
    f=min(F-starts[i],frames[i]);u=ctrl(i,f)
    out=layout(i).copy()
    c.putText(out,'F %04d    %05.2f s'%(F,F/60),(2620,58),c.FONT_HERSHEY_SIMPLEX,1,(245,245,245),2,c.LINE_AA)
    for j in range(8):
        x=14+j%4*764;y=107+j//4*565
        a=body(i,u,j)
        if j==4:
            dx=round(-15*u) if i==3 else 0
            roi=a[:99,115+dx:245+dx]
            orig=roi.copy()
            prepare_nape(roi)
            if i==2:roi[:]=c.addWeighted(roi,1-ease(u*10),orig,ease(u*10),0)
        out[y+5:y+548,x+13:x+375]=a
        if i==4:out[y+96:y+449,x+382:x+746]=pose_panel(j,round(45*u,9))[1]
        else:out[y+107:y+435,x+400:x+728]=crop(a,i,j)
    c.rectangle(out,(20+i*435,1241),(20+i*435+round(414*f/frames[i]),1245),(128,122,10),-1)
    return out
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','3072x1296','-r','60','-i','-','-c:v','libx264','-threads','6','-preset','veryfast','-qp','5','-x264-params','ipratio=1:pbratio=1:aq-mode=0','-pix_fmt','yuv420p','-movflags','+faststart','koyomi-v65-seven.mp4'],stdin=subprocess.PIPE)
    bounds=[362,543,0,0];idle=None
    for F in range(2110):
        a=frame(F)
        tiles=np.stack([a[112+j//4*565:655+j//4*565,27+j%4*764:389+j%4*764] for j in range(8)])
        if F==0:idle=tiles.copy()
        if F in starts+[s+f for s,f in zip(starts,frames)]+[2109]:assert np.array_equal(tiles,idle),F
        mask=np.min(tiles[:,:,:,0],axis=0)<200
        y,x=np.where(mask)
        bounds=[int(min(bounds[0],x.min())),int(min(bounds[1],y.min())),int(max(bounds[2],x.max())),int(max(bounds[3],y.max()))]
        if F%150==0:print(F,bounds,flush=True)
        if F in peaks:c.imwrite(str(F)+'.jpg',c.resize(a,(1536,648),interpolation=c.INTER_AREA))
        p.stdin.write(memoryview(a))
    p.stdin.close();assert p.wait()==0
    json.dump(dict(bounds=bounds,idle_return=True),open('source-check.json','w'))
