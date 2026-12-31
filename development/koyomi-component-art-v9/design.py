from fit import *
def setup(key,idx=0):
 p,i,a=key;k=int(a)//45;d=D[i+'-'+a.zfill(3)]
 ref=tile(cv.imread(str(P/f'koyomi-base-motion-art-v2/art/{i}.png')),k)
 b=old(key);im=cv.imread(str(B/b['src']))
 file,l=opts[key][idx]['src'].split('#');g=tile(cv.imread(file),int(l))
 y,x=np.indices(im.shape[:2],dtype='f');X,Y,R,yaw=d['head'];stop=int(Y+1.85*R)
 def gray(m):return cv.cvtColor(m,cv.COLOR_BGR2GRAY)
 def clip(m):return np.clip(m,0,1)
 flow=cv.calcOpticalFlowFarneback(gray(im),gray(g),None,.5,4,13,5,5,1.2,0)
 h,s,v=cv.split(cv.cvtColor(im,cv.COLOR_BGR2HSV))
 if p=='back':
  hair=((h>30)&(h<100)&(s>52)&(abs(x-171)<38)&(y>59)&(y<143))
  region=cv.GaussianBlur(hair.astype('f'),(0,0),.6)
 else:
  region=clip((cv.distanceTransform(mask(im),2,5)-1)/2)*clip((s.astype('f')-40)/50)
  region*=clip((y-stop)/9)*clip((d['j']['C'][1]+17-y)/10)
 for j,t in b['mark'].items():
  u,v=t[:2];region*=clip((np.hypot(x-u,y-v)-(21 if p=='cardigan' and j in 'Ww' else 7))/4)
 buf=im.tobytes()+g.tobytes()+np.dstack([flow,region]).astype('<f4').tobytes()
 return buf,ref,d
def render(key,buf,params,raw=False):
 data=subprocess.check_output(['node','draw.mjs',json.dumps([params,raw,key[0]])],input=buf)
 if raw:
  yield from zip(params,np.frombuffer(data,np.uint8).reshape(-1,543,362,3))
 else:
  for t,png in zip(params,data.split(b'\x89PNG\r\n\x1a\n')[1:]):yield t,b'\x89PNG\r\n\x1a\n'+png
def light(im):
 m=cv.imread(str(B/'final/back-02-135.png'));h,s,v=cv.split(cv.cvtColor(m,cv.COLOR_BGR2HSV));y,x=np.indices(h.shape)
 sel=(h>30)&(h<100)&(s>65)&(abs(x-171)<37)&(y>62)&(y<141)
 L=cv.cvtColor(im,cv.COLOR_BGR2Lab)[:,:,0]* (100./255)
 return [round(float(L[mask].mean()),3) for mask in [sel,sel&(h<55),sel&(h>=55)]]
