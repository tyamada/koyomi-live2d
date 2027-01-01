from render43 import *
@lru_cache(None)
def font(sz,b):return ImageFont.truetype(glob.glob("/System/Library/Fonts/ヒラ* W%d.ttc"%b)[-1],sz)
from pathlib import Path
def text(x,y,s,size=24,c='#183149'):
 d.text((x,y),s,font=font(size,6),fill=c,anchor='lm')
angles=[0,45,270]
data=[json.load(open('pose%d.json'%a)) for a in angles]
old=json.load(open('pose42.json'))
proc=sp.Popen('ffmpeg -loglevel error -y -f rawvideo -pixel_format rgb24 -video_size 1920x1080 -framerate 60 -i - -c:v libx264 -threads 3 -preset veryfast -crf 15 -pix_fmt yuv420p -movflags +faststart explain43.mp4'.split(),stdin=sp.PIPE)
for k in range(0,456,2):
 im=Image.new('RGB',(1920,1080),'#eef4f7');d=ImageDraw.Draw(im)
 d.rectangle((0,0,1920,88),'#132e48')
 text(36,43,'小坂こよみ　／　素体の7動作',31,'white')
 text(625,43,'説明　　右前腕と手のひら',30,'#85e0d1')
 text(1500,43,'F %03d      %04.2f / 3.80 秒'%(k//2,k/120),24,'white')
 base=vv.key(old[k])
 for j,a in enumerate(angles):
  u=26+628*j
  text(u+212,125,['正面　0°','斜め前　45°','側面　270°'][j],27)
  b=vv.key(data[j][k])
  for i,shape in enumerate([base,b]):
   y=158+i*446
   pic=render(shape[int(a==270)],[-85,-80,45][j],201,1.98,a,610,430)
   im.paste(Image.fromarray(pic),(u,y))
   d.rounded_rectangle((u+13,y+13,u+98,y+53),10,'#425771' if i==0 else '#007e79')
   text(u+31,y+32,['v42','v43'][i],21,'white')
 d.rounded_rectangle((26,1051,1892,1058),3,'#c4d6dc')
 d.rounded_rectangle((26,1051,26+1866*(k+2)/456,1058),3,'#008985')
 proc.stdin.write(im.tobytes())
proc.stdin.close();assert proc.wait()==0
