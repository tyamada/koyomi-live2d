from score6 import *
import subprocess
def sdf(m):
 a=np.uint8(m);return cv.distanceTransform(a,2,5)-cv.distanceTransform(1-a,2,5)-(a.astype(np.float32)-.5)
def reg(key,z,scale=1,refine=0,height=0):
 p,i,a=key;k=int(a)//45;d=D[i+'-'+a.zfill(3)]
 base=cv.resize(cv.imread(str(P/f'koyomi-base-art-v1/art/{k*45:03}.png')),(362,543),interpolation=cv.INTER_AREA) if i=='00' else tile(cv.imread(str(P/f'koyomi-base-motion-art-v2/art/{i}.png')),k)
 path,l=z['src'].split('#');im=tile(cv.imread(path),int(l))
 m0=mask(base);m1=mask(im)
 # Fill interior marker holes for contour measurement.
 for m in (m0,m1):
  cnt,_=cv.findContours(m,cv.RETR_LIST,cv.CHAIN_APPROX_SIMPLE);cnt=[q for q in cnt if cv.contourArea(q)<210]
  for q in cnt:cv.drawContours(m,[q],-1,1,-1)
 r=sdf(m0);s=sdf(m1)
 y,x=np.indices(r.shape,dtype=np.float32);xy=np.stack([x,y],2)
 def blur(a,t):return cv.GaussianBlur(a,(0,0),t)
 def sample(a,b):return cv.remap(a,b,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 flow=xy*0
 h=d['head'];stop=h[1]+h[2]*1.75
 conf=np.clip((y-stop)/12,0,1)
 if p=='skirt':
  cy=d['j'].get('C',[180,230])[1]
  conf*=1-.57*np.clip(np.minimum(y-cy+18,cy+104-y)/16,0,1)
 if p in ('back','bangs','clip'):conf*=np.clip((y-stop-6)/15,0,1) if p!='clip' else 1
 r=blur(r,1.1);s=blur(s,1.1)
 gy0,gx0=np.gradient(s)
 for sig in (5,3,1.8,1.2):
  f=sample(s,xy+flow)
  dist=f-r
  gy,gx=sample(gy0,xy+flow),sample(gx0,xy+flow)
  weight=np.exp(-np.square(r/(1.2+sig)))*np.clip((9-abs(dist))/5,0,1)*conf
  v=-np.stack([gx,gy],2)*(np.clip(dist,-3,3)*weight/(gx*gx+gy*gy+.03))[:,:,None]
  flow+=blur(v,sig)/(blur(weight,sig)[:,:,None]+.04)
  flow=blur(flow,1.05)
 flow*=np.minimum(1,4/(np.linalg.norm(flow,axis=2)+.00001))[:,:,None]
 # Register colored landmark centers to the new projection and preserve their white borders.
 dots=[]
 for j,row in js[key].items():
  if row[-1]!='検出':continue
  xx,yy=d['j'][j]
  if j in z['mark'] and z['mark'][j][-1]<=10:
   xx,yy=z['mark'][j][:2]
   tx,ty=xx,yy
   for _ in range(5):
    dx,dy=flow[int(ty+.5),int(tx+.5)]*scale;tx=xx-float(dx);ty=yy-float(dy)
   xx,yy=tx,ty
  ox,oy=d['j'][j]
  shift=np.array([xx-ox,yy-oy]);dist=np.linalg.norm(shift)
  cap=5.5 if p=='cardigan' and j=='w' else 3.8
  if dist>cap:ox,oy=np.array([xx,yy])-shift*cap/dist
  if j in z['mark'] and z['mark'][j][-1]<=10:
   mx,my=z['mark'][j][:2]
   sl=np.s_[max(0,int(oy)-15):int(oy)+16,max(0,int(ox)-15):int(ox)+16]
   t=xy[sl]-[ox,oy];r2=np.linalg.norm(t,axis=2)
   # Keep each marker circular under local contour registration.
   stretch=np.minimum(.55,np.maximum(0,2.15/(r2+.01)))
   adjusted=(t*(1+stretch[:,:,None])+[mx,my])-xy[sl]
   weight=np.clip((14-r2)/10,0,1);weight=weight*weight*(3-2*weight)
   flow[sl]+=((adjusted-flow[sl])*weight[:,:,None]).astype('f')
  dots.append([float(ox),float(oy)])
 if refine==2:flow*=0.98
 if refine:
  # Fit the contour again after landmark alignment; retain a single sampling step.
  f0=flow.copy()
  for sig in ((2.3,1.25,.8,.7) if refine==2 else (2.3,1.25,.8)):
   f=sample(s,xy+flow)
   gy,gx=sample(gy0,xy+flow),sample(gx0,xy+flow)
   delta=f-r
   weight=np.exp(-np.square(r/1.85))*np.clip((9-abs(delta))/4,0,1)*np.clip((y-stop+4)/6,0,1)
   v=-np.stack([gx,gy],2)*(np.clip(delta+0.08,-2,2)*weight/(gx*gx+gy*gy+.06))[:,:,None]
   flow+=blur(v,sig)/(blur(weight,sig)[:,:,None]+.045)

  if p=='cardigan':
   flow=blur(flow,2.1)*.73
  if p=='skirt':
   cy=d['j'].get('C',[180,230])[1]
   cx=d['j'].get('C',[180,230])[0]
   if i=='09':cx=191
   if i=='17' and a=='135':cx=216;cy=275
   if i=='17' and a=='225':cx=145
   # Smooth change of projection across the fabric only.
   area=np.clip((y-cy+20)/22,0,1)*np.clip((cy+109-y)/25,0,1)*np.clip((81-abs(x-cx))/16,0,1)
   flare=np.clip((y-cy+6)/54,0,1)*np.clip((cy+100-y)/28,0,1)
   flow=flow*(1-area[:,:,None])+blur(f0,3)*area[:,:,None]*.36
   flow[:,:,0]+=np.clip((x-cx)*{1:.06,2:.125,3:0,4:-.05,5:.032}[refine],-7,7)*flare*area
   if i=='04' and a in ('180','225'):
    flow[:,:,1]+=np.clip((y-cy)/65,0,1)*area*(3 if refine==1 else 5)
   # Preserve arm breadth near white guide rings
   flow=blur(flow,.86)
   # Waist alignment by measured belt height, retaining natural hem and knees.
   if i in ('13','14'):
    u=np.clip(1-abs(x-cx)/65,0,1);v=1-np.clip((abs(y-cy)-16)/27,0,1)
    flow[:,:,1]+=height*np.minimum(u*4,1)*v*np.clip((cy+15-y)/15,0,1)
    for dot in dots:
     if abs(dot[1]-cy)<5 and abs(dot[0]-cx)<49:dot[1]-=height
   if i=='17' and a=='135':
    flow[:,:,0]+=np.clip((x-cx)*.055,-4,4)*flare*area
    flow[:,:,1]+=height*np.clip((y-313)/20,0,1)*np.clip((370-y)/15,0,1)*area
   feet=np.clip((y-475)/14,0,1)[:,:,None]
   flow=flow*(1-feet)+blur(flow,2.3)*feet

 return subprocess.check_output(['node' ,'vivid.mjs','register',json.dumps(dots)],input=im.tobytes()+b'00'+(flow*scale).astype('<f4').tobytes())
def assess(key,b):
 p,i,a=key;k=int(a)//45
 img=cv.imdecode(np.frombuffer(b,np.uint8),1)
 z=measure(p+'-'+i,k,img);z.update(costs(p,i,k,z));s=check(key,z['mark']);z.update(st=s,light=z['weak'],lost=sum(u!='検出' for u in s.values()),max=max([z['mark'][j][-1] for j,u in s.items() if u=='検出'] or [0]))
 z['missing']=''.join(j for j,r in js[key].items() if r[-1]=='検出' and s[j]!='検出')
 return z
