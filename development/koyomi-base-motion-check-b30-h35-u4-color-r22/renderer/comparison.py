from extract import *
import subprocess
readers=[c.VideoCapture(str(root/f'play-{j}.mp4')) for root in (Path(os.environ['Y21']),Path('.')) for j in (3,)]
p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1920x900 -r 30 -i - -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p -movflags +faststart compare.mp4'.split(),stdin=subprocess.PIPE)
for i in range(300,450):
 img=np.full((900,1920,3),(61,44,47),'uint8')
 for side,cap in enumerate(readers):
  ok,a=cap.read();assert ok
  for idx,x in enumerate((480,1440)):
   j=2*side+idx
   img[82:882,j*480:(j+1)*480]=a[166:966,x-240:x+240]
   c.putText(img,['r21','r22'][side]+'  /  '+['135','225'][idx]+' deg',(j*480+36,51),0,.79,(193,227,252) if j<2 else (208,246,163),2,16)
 c.putText(img,f'{i/30:.2f}s',(1807,51),0,.68,(255,255,255),2,16)
 img[82:882,958:962]=[95,110,119]
 p.stdin.write(img.tobytes())
p.stdin.close();assert p.wait()==0
