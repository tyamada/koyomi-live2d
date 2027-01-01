from yaw import *
from PIL import Image,ImageDraw,ImageFont
import glob,subprocess
W,H=2304,1296
def font(n,w=5):
    return ImageFont.truetype(glob.glob('/System/Library/Fonts/*W%d.ttc'%w)[0],n)
@lru_cache(None)
def layout(slow):
    a=Image.new('RGB',(W,H),'#e7eff1')
    d=ImageDraw.Draw(a)
    d.rectangle((0,0,W,92),fill='#102b40')
    d.text((32,18),'小坂こよみ   /   素体の7動作',font=font(33,6),fill='white')
    d.text((488,30),'原画着色版   v65',font=font(21),fill='#92e3d7')
    d.text((917,17),'顔の左右往復',font=font(37,6),fill='white')
    d.text((1310,25),'半速   × 0.5' if slow else '等速   × 1.0',font=font(26,6),fill='#9deaeb')
    for j in range(8):
        x=14+j%4*572;y=107+j//4*565
        d.rounded_rectangle((x,y,x+558,y+552),radius=16,fill='white')
        d.text((x+200,y+21),str(45*j)+'°',font=font(33,6),fill='#136663')
        d.text((x+321,y+32),['正面','斜め前','側面','斜め後ろ','背面','斜め後ろ','側面','斜め前'][j],font=font(21),fill='#496576')
        d.line((x+183,y+31,x+183,y+522),fill='#d6e4e6',width=2)
        d.text((x+203,y+470),'頭頂',font=font(18),fill='#107877')
        d.text((x+322,y+470),'目の高さ',font=font(18),fill='#a65228')
        d.text((x+464,y+470),'襟元',font=font(18),fill='#485e88')
        for l,col in zip([204,322,464],['#148480','#c77331','#536999']):
            d.rectangle((x+l,y+506,x+l+40,y+509),fill=col)
    d.text((24,1241),'画面左へ 45°',font=font(23),fill='#274b64')
    d.text((2122,1241),'画面右へ 45°',font=font(23),fill='#274b64')
    d.text((993,1241),'正面',font=font(21),fill='#274b64')
    return cv.cvtColor(np.array(a),cv.COLOR_RGB2BGR)
bodies=[cv.imread('art/base%d.png'%j) for j in range(8)]
def panel(j,f):
    return pose_panel(j,round(angle(f),9))
@lru_cache(maxsize=2300)
def pose_panel(j,theta,correct_join=True):
    a=head(j,theta)
    body=np.full((543,170,3),255,'uint8');body[99:]=bodies[j]
    body[:99,20:150]=cv.resize(a,(130,99),interpolation=cv.INTER_AREA)
    full=body
    detail=np.vstack((a,cv.resize(body[99:126,20:150],(520,108),interpolation=cv.INTER_CUBIC)))
    if j in (2,4,5,6,7):
        # Extend the collar's original skin colour across the join in the magnified panel.
        l,r=necks[j]
        field=detail[95*K:103*K,(l+1)*K:(r-1)*K]
        ref=field[4*K:5*K].mean(axis=0,keepdims=True)
        u=np.clip((4-np.abs(np.arange(8*K)/K-4))/2,0,1)[:,None,None]
        w=u*u*(3-2*u)
        field[:]=np.rint(field*(1-w)+ref*w)
    enlarged=cv.resize(detail,(364,353),interpolation=cv.INTER_AREA)
    if j in (5,6):
        # Filter after fractional area resampling, where rounding can introduce
        # one-code-value stripes even across vertically constant source colours.
        y0=round(99*353/126)
        left,right=round((l+1)*2.8),round((r-1)*2.8)
        skin=enlarged[y0-12:y0+13,left:right]
        profile=np.median(skin[8:17],axis=0,keepdims=True).astype('f')
        if j==5:
            profile=cv.GaussianBlur(profile,(13,1),2.6)
            profile=np.median(profile,axis=1,keepdims=True)
        t=np.clip((12-np.abs(np.arange(-12,13)))/4,0,1)[:,None,None]
        weight=t*t*(3-2*t)
        skin[:]=np.rint(skin*(1-weight)+profile*weight)
        if j==6 and correct_join:
            # Soften only the transition from the moving jaw shadow to the
            # fixed neck colour. Exclude the chin line and the collar.
            top=y0-25
            strip=enlarged[top:y0-6,left:right]
            def ease(t):
                t=np.clip(t,0,1)
                return t*t*(3-2*t)
            dy=np.arange(len(strip),dtype='f')[:,None,None]
            alpha=ease(dy/17)*ease((strip[:,:,2:3].astype('f')-142)/76)
            strip[:]=np.rint(strip*(1-alpha)+profile*alpha)
    return full,enlarged
def prepare_nape(bgr):
    # Soft, per-channel compensation at the BGR to YUV420 delivery boundary.
    # Keep the contour, collar and moving ears out of the correction.
    a=bgr[68:99,50:81]
    y,x=np.mgrid[68:99,50:81].astype('f')
    def ease(t):
        t=np.clip(t,0,1)
        return t*t*(3-2*t)
    w=ease((x-52)/3)*ease((78-x)/3)*ease((y-69)/8)*ease((99-y)/4)
    b,g,r=cv.split(a.astype('f'))
    w*=ease((r-b-20)/30)*ease((r-188)/40)
    a[:]=np.rint(np.minimum(a.astype('f')+w[:,:,None]*[2,1,2],255))

def frame(f,slow=False):
    dst=layout(slow).copy()
    for j in range(8):
        x=14+j%4*572;y=107+j//4*565
        full,p=panel(j,f)
        dst[y+5:y+548,x+7:x+177]=full
        dst[y+90:y+443,x+190:x+554]=p
        if j==4:prepare_nape(dst[y+5:y+104,x+27:x+157])
        for h,col in zip((10,62,[116,113,112,108,112,109,110,117][j]),[(128,132,20),(49,115,199),(153,105,83)]):
            yy=y+90+round(h*2.8)
            for l in (x+198,x+510):cv.line(dst,(l,yy),(l+31,yy),col,2,cv.LINE_AA)
    v=angle(f)
    cv.putText(dst,'F %03d     %+.2f deg'%(f,v),(1820,58),cv.FONT_HERSHEY_SIMPLEX,1,(245,245,245),2,cv.LINE_AA)
    for l,r in [(229,965),(1320,2075)]:
        cv.line(dst,(l,1262),(r,1262),(183,197,194),4)
    cx=round(1152+v*20)
    cv.line(dst,(1152,1280),(cx,1280),(130,135,13),4)
    cv.circle(dst,(cx,1280),9,(116,118,12),-1,cv.LINE_AA)
    return dst
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','2304x1296','-r','60','-i','-','-c:v','libx264','-threads','5','-preset','veryfast','-qp','1','-x264-params','ipratio=1:pbratio=1:aq-mode=0','-pix_fmt','yuv420p','-movflags','+faststart','koyomi-v65-turn.mp4'],stdin=subprocess.PIPE)
    for slow in (False,True):
        for f in range(345):
            a=frame(f,slow)
            if f==84 and not slow:cv.imwrite('peak.png',a)
            for _ in range(1+int(slow)+(29 if f==344 else 0)):p.stdin.write(memoryview(a))
        print(slow,flush=True)
    p.stdin.close()
    assert p.wait()==0
