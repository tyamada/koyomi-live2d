from render import *
from PIL import Image,ImageDraw,ImageFont
import glob,sys,subprocess,functools
names=['あいさつ','説明','お礼','左右の重心移動','顔の左右往復','口の開閉','呼吸']
W,H=2304,1296
def font(size,w=5):return ImageFont.truetype(glob.glob('/System/Library/Fonts/*W%d.ttc'%w)[0],size)
@functools.lru_cache(maxsize=2)
def layout(i):
 a=Image.new('RGB',(W,H),'#edf2f3');d=ImageDraw.Draw(a)
 d.rectangle((0,0,W,87),'#172f42')
 d.text((32,19),'小坂こよみ   /   素体の7動作',font=font(31,6),fill='white')
 d.text((465,29),'原画着色版   v51',font=font(21),fill='#8de1d1')
 d.text((860,16),'0%d   %s'%(i+1,names[i]),font=font(36,6),fill='white')
 for j in range(8):
  x=16+572*(j%4);y=101+577*(j//4)
  d.rounded_rectangle((x,y,x+555,y+563),radius=15,fill='white')
  d.text((x+17,y+15),str(45*j)+'°',font=font(25,6),fill='#176e70')
  d.text((x+17,y+51),['正面','斜め前','側面','斜め後ろ','背面','斜め後ろ','側面','斜め前'][j],font=font(16),fill='#5c7180')
 for k,name in enumerate(names):
  x=16+k*326
  d.text((x+12,1250),f'0{k+1}   {name}',font=font(21,6),fill='#006659' if k==i else '#687b88')
 return c.cvtColor(np.array(a),c.COLOR_RGB2BGR)
def frame(F):
 i=max(k for k,s in enumerate(starts) if s<=F)
 f=min(F-starts[i],frames[i]);u=ctrl(i,f)
 out=layout(i).copy()
 c.putText(out,'F %04d    %05.2f s'%(F,F/60),(1900,55),c.FONT_HERSHEY_SIMPLEX,.95,(226,245,247),2,c.LINE_AA)
 for j in range(8):
  x=16+572*(j%4)+97;y=111+577*(j//4)
  a=view(i,u,j)
  if min(a[:3].min(),a[-3:].min(),a[:,:3].min(),a[:,-3:].min())<200:print('edge',F,j,flush=True)
  out[y:y+543,x:x+362]=a
 c.rectangle(out,(16+i*326,1250),(16+i*326+int(312*f/frames[i]),1253),(133,158,26),-1)
 return out
if __name__=='__main__':
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','2304x1296','-r','60','-i','-','-c:v','libx264','-threads','5','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart','seven-v51.mp4'],stdin=subprocess.PIPE)
 for F in range(2110):
  a=frame(F)
  if F in [96,350,628,891,1016,1220,1370,1646,1948]:c.imwrite('F%d.png'%F,a)
  if F%100==0:print(F,flush=True)
  p.stdin.write(memoryview(a))
 p.stdin.close();assert p.wait()==0
