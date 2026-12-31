import subprocess as sp,sys,cv2 as c,os
from pathlib import Path
from color import convert,np
def encode(gain,crf,output):
 src=Path(os.environ['Y17'])/'view-3.mp4'
 cap=c.VideoCapture(str(src))
 pre=sp.Popen(['ffmpeg','-v','error','-i',str(src),'-vf',f"split[g][u];[g]scale=flags=gauss+full_chroma_inp:out_v_chr_pos=128,format=yuv420p[base];[u]scale=flags=bicubic+full_chroma_inp,format=yuv420p,crop=1920:116:0:480[waist];[base][waist]overlay=0:480,split[a][b];[b]crop=1920:128:0:600,unsharp=3:3:0:3:3:1.3[c];[a][c]overlay=0:600",'-f','rawvideo','-'],stdout=sp.PIPE)
 enc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-threads','3','-preset','fast','-crf',str(crf),'-pix_fmt','yuv420p','-g','60','-x264-params','zones=96,99,b=1.4/100,149,b=2.6','-movflags','+faststart',output],stdin=sp.PIPE)
 for j in range(150):
  ok,a=cap.read();assert ok
  y=np.frombuffer(pre.stdout.read(1620*1920),'uint8').reshape(1620,1920)
  enc.stdin.write(convert(a,gain,y,j).data)
 enc.stdin.close();cap.release()
 assert pre.wait()==enc.wait()==0
if __name__=='__main__':encode(float(sys.argv[1]),sys.argv[2],sys.argv[3])
