from fit import *
key=targets[0];name='back-02-135.png'
base=cv.imread(str(B/'retouched'/name))
prev=cv.imread(str(P/'koyomi-component-art-v7/revised'/name))
ref=tile(cv.imread(str(P/'koyomi-base-motion-art-v2/art/02.png')),3)
d=D['02-135']
y,x=np.indices(base.shape[:2],dtype='f')
h,s,v=cv.split(cv.cvtColor(cv.imread(str(P/'koyomi-component-art-v8/final'/name)),cv.COLOR_BGR2HSV))
sel=(h>30)&(h<100)&(s>65)&(abs(x-171)<37)&(y>62)&(y<141)
roi=sel&(x>=176)&(y>=95)
def setup():
 gen=cv.resize(cv.imread('redraw.png'),(128,128),interpolation=cv.INTER_AREA)
 g=cv.copyMakeBorder(gen,40,375,108,126,cv.BORDER_CONSTANT,value=(255,255,255))
 def gray(z):return cv.cvtColor(z,cv.COLOR_BGR2GRAY)
 flow=cv.calcOpticalFlowFarneback(gray(base),gray(g),None,.5,3,11,4,5,1.2,0)
 flow*=np.minimum(1,1.6/(np.linalg.norm(flow,axis=2)+1e-6))[:,:,None]
 weight=cv.GaussianBlur(cv.dilate(sel.astype("f"),np.ones((3,3),np.uint8)),(0,0),.7)
 weight*=np.clip((x-145)/12,0,1)*np.clip((y-61)/5,0,1)
 for u,v,*_ in old(key)['mark'].values():weight*=np.clip((np.hypot(x-u,y-v)-7)/3,0,1)
 return base.tobytes()+g.tobytes()+np.dstack([flow,weight]).astype('<f4').tobytes()
def render(key,buf,params,raw=False):
 data=subprocess.check_output(['node','draw.mjs',json.dumps([params,raw,key[0]])],input=buf)
 if raw:
  yield from zip(params,np.frombuffer(data,np.uint8).reshape(-1,543,362,3))
 else:
  for t,png in zip(params,data.split(b'\x89PNG\r\n\x1a\n')[1:]):yield t,b'\x89PNG\r\n\x1a\n'+png
def lum(im):return cv.cvtColor(im,cv.COLOR_BGR2Lab)[:,:,0]*(100./255)
def light(im):
 L=lum(im)
 return [round(float(L[m].mean()),3) for m in (sel,sel&(h<55),sel&(h>=55),roi,roi&(h<55),roi&(h>=55))]+[round(float(np.abs(L[roi]-lum(prev)[roi]).mean()),3)]
crown=sel&(x>=157)&(x<=182)&(y<=87)
arm=sel&(x>=192)&(y>=84)&(y<=114)
def stats(im):
 L=lum(im);R=lum(prev)
 return [round(float(n),3) for m in (crown,arm,roi,sel) for n in (L[m].mean(),np.abs(L[m]-R[m]).mean(),np.maximum(R[m]-L[m],0).mean())]
