from pathlib import Path
import numpy as np,cv2 as cv,json,csv
from scipy.ndimage import label
from scipy.optimize import least_squares
poses=json.loads(Path('samples.json').read_text())
labels=['idle','greeting','explain','bow','left','right','turnR','turnL','closed','open','inhale']
obs=[];rays=[]
for name,d in zip(labels,poses):
 tag=d['n']
 im=cv.imread(str(Path('../koyomi-seven-motion-v4/art' if tag in ['neutral','left','right'] else '../koyomi-seven-motion-v2/src')/(tag+'.png')))
 for j in range(8):
  a=im[j//4*543:j//4*543+543,j%4*362:j%4*362+362]
  r,g,b=a[:,:,::-1].astype(float).transpose(2,0,1)
  fg=a.min(2)<224
  for y,row in enumerate(fg):
   p=np.where(np.diff(np.r_[False,row,False]))[0].reshape(-1,2)
   for l,h in p:
    if h-l>=3:rays.append([name,j*45,y,l,h-1])
  if name!='idle':continue
  # Central clothing, skin of head, right and left colour regions.
  gold=(r>g+5)&(g>b+45)&(g>120)
  purple=(b>r+6)&(b>g+14)&(r<165)&(g<150)
  red=(r>g+38)&(r>b+28)&(g<190)
  teal=(g>r+28)&(b>r+26)
  for y in range(12,532):
   if 91<=y<112:continue
   if y<91:labels2=[('head',fg)]
   elif y<239:labels2=[('body',gold|purple)]
   else:labels2=[]
   if y>=242:labels2.extend([('legR',red),('legL',teal)])
   if 119<=y<=151:labels2.extend([('sleeveR',red),('sleeveL',teal)])
   for kind,mask in labels2:
    if j in (2,6) and kind=='body':mask=fg
    if j in (2,6) and kind.startswith('leg'):
     if (j==2)==kind.endswith('R'):continue
     mask=fg
    if j in (2,6) and kind.startswith('sleeve') and (j==2)==kind.endswith('R'):continue
    xs=np.where(mask[y])[0]
    if len(xs)<4:continue
    runs=np.split(xs,np.where(np.diff(xs)>6)[0]+1)
    run=max(runs,key=len)
    if len(run)<5:continue
    l,h=run[0],run[-1]
    if kind=='body' and j not in (2,6) and y>=169:
     # Fill hidden shirt edges only from matching front/back observations.
     if j%2 and (y<186 or y>219):continue
    obs.append([kind,j*45,y,l,h,h-l+1])
def write(f,h,r):
 with open(f,'w') as fd:
  w=csv.writer(fd,lineterminator='\n');w.writerow(h.split());w.writerows(r)
write('silhouettes.csv','pose angle y x_first x_last',rays)
write('measurements.csv','region angle y x_first x_last width',obs)
profiles={}
for kind,ys in [('head',[14,20,32,46,55,65,74,83,89]),('body',[120,136,150,170,185,200,210,220,230,236]),('leg',[248,260,275,292,310,330,350,370,390,405,425,450,470,480,500,520]),('sleeve',[126,140,149])]:
 profiles[kind]={}
 for y in ys:
  vals=np.array([[a,w] for k,a,h,l,r,w in obs if k.startswith(kind) and abs(h-y)<=2],float)
  w=np.array([np.median(vals[vals[:,0]==a,1]) if a in vals[:,0] else np.nan for a in range(0,360,45)])
  dirs=np.arange(8)*np.pi/4
  def residual(t):return (np.hypot(t[0]*np.cos(dirs),t[1]*np.sin(dirs))-w)[np.isfinite(w)]
  fit=least_squares(residual,[np.nanmedian(w)]*2,loss='soft_l1',f_scale=2).x
  estimates=[*np.round(fit,2),round(float(np.nanmedian(w[[0,4]])),2),round(float(np.nanmedian(w[[2,6]])),2)]
  print(kind,y,*estimates)
  profiles[kind][y]=estimates
Path('widths.json').write_text(json.dumps(profiles,indent=1,allow_nan=False)+'\n')
