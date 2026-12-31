from fit import *
def setup(key):
 p,i,a=key;k=int(a)//45;d=D[i+'-'+a.zfill(3)]
 ref=tile(cv.imread(str(P/f'koyomi-base-motion-art-v2/art/{i}.png')),k)
 b=old(key);im=cv.imread(str(B/b['src']))
 file,l=opts[key][0]['src'].split('#');g=tile(cv.imread(file),int(l))
 y,x=np.indices(im.shape[:2],dtype='f');X,Y,R,yaw=d['head'];stop=int(Y+1.85*R)
 def gray(m):return cv.cvtColor(m,cv.COLOR_BGR2GRAY)
 def flow(u,v):return cv.calcOpticalFlowFarneback(gray(u),gray(v),None,.5,4,7 if p=='skirt' else 11,5,5,1.2,0)
 def clip(m):return np.clip(m,0,1)
 fg=flow(im,g);fa=flow(ref,im);fh=flow(ref,g)
 if p in ("bangs","back"):
  for v in [fa,fh,fg]:v*=np.minimum(1,2.2/(np.linalg.norm(v,axis=2)+1e-5))[:,:,None]
 h,s,v=cv.split(cv.cvtColor(im,cv.COLOR_BGR2HSV))
 hair=((h>32)&(s>66)) if p=='back' else ((h>145)&(s>60)) if p=='bangs' else ((h>15)&(s>130)) if p=='clip' else np.zeros_like(h)
 hair=cv.GaussianBlur(cv.dilate(hair.astype('f'),np.ones((5,5),np.uint8)),(0,0),1.3)
 if key in goal:
  region=clip((1.47-np.hypot((x-X)/R,(y-Y-R*.25)/(R*1.1)))*4)*clip((stop-y)/9)
  if p=='clip':region*=clip((.45-hair)*4)
 else:
  region=clip((cv.distanceTransform(mask(im),2,5)-1)/2)*clip((s.astype('f')-48)/60)
  if p=='cardigan':region*=clip((y-stop)/9)*clip((d['j']['C'][1]+17-y)/10)
  else:region*=clip((y-335)/10)
 for j,t in b['mark'].items():
  u,v=t[:2];region*=clip((np.hypot(x-u,y-v)-(20 if p=='cardigan' and j in 'Ww' else 7))/4)
 shade=clip(1.35-((y-Y)/R-.4)**2*.4) if p!="bangs" else np.ones_like(y)
 buf=im.tobytes()+g.tobytes()+np.dstack([fa,fh,fg,region,hair,shade,y>=stop]).astype('<f4').tobytes()
 return buf,ref,d
def render(key,buf,params):
 data=subprocess.check_output(['node','draw.mjs',json.dumps([params,[],key[0]])],input=buf)
 for t,png in zip(params,data.split(b'\x89PNG\r\n\x1a\n')[1:]):yield t,b'\x89PNG\r\n\x1a\n'+png
