from compare import *
def thumb(im,d,v=(0,0)):
 x,y,r,yaw=d['head'];x+=v[0];y+=v[1]
 return cv.getRectSubPix(im,(62,62),(float(x),float(y+r*.53)))
def faceclass(im,refs,k,d,shift):
 a=thumb(im,d,shift)
 vals=[]
 for ref in refs:
  z=cv.matchTemplate(a,ref[12:53,10:52],cv.TM_CCOEFF_NORMED)
  vals.append(float(z.max()))
 # Different views must differ substantially; opposite backs can be visually identical.
 q=int(np.argmax(vals))
 return [q*45,round(vals[q]-vals[k],4),round(vals[k],4)]
def field(im,d,p,shift):
 x,y,r,yaw=d['head'];x+=shift[0];y+=shift[1]
 j=d['j'];cy=j.get('C',[180,230])[1];ny=j.get('N',[180,120])[1]
 if p in ('back','bangs','side','clip'):
  a=crop(im,x,y+.14*r,1.58*r,1.6*r)
 elif p=='cardigan':a=im[int(ny):int(cy+20)]
 elif p=='skirt':a=im[int(cy-16):int(cy+80)]
 elif p=='ribbon':a=im[int(ny-8):int(ny+54)]
 else:
  low=min([v[1] for key,v in j.items() if key in 'Aa'] or [450])
  a=im[max(0,int(low-(115 if p=='socks' else 14))):]
 h,s,v=cv.split(cv.cvtColor(a,cv.COLOR_BGR2HSV))
 cut={'skirt':(h>40)&(h<152),'bangs':(h>=145)|(h<6),'side':(h>=101)&(h<=148),'back':(h>=33)&(h<97),'clip':(h>=14)&(h<=31)&(s>146),'cardigan':(h>75)|(h<9),'ribbon':(h>146)|(h<6),'socks':(h<25)|((h>42)&(h<=92)),'shoes':(h<33)|(h>96)}[p]&(s>66)&(v>47)
 hist=np.bincount((h[cut]//5),minlength=36).astype(float)
 hist=(np.roll(hist,1)+np.roll(hist,-1)+2*hist)/4
 hist=hist/max(1,hist.sum())
 # Approximate colored strand groups along the widest scan line; not semantic IDs.
 runs=[]
 if p in ('side','back','bangs'):
  for yy in range(len(h)):
   ids=np.flatnonzero(cut[yy])
   if len(ids)<5:continue
   diff=np.abs(np.diff(h[yy,ids].astype(int)))
   sep=(np.diff(ids)>1)|(np.minimum(diff,180-diff)>9)|(np.abs(np.diff(v[yy,ids].astype(int)))>65)
   runs.append(sum(np.diff(np.r_[-1,np.flatnonzero(sep),len(ids)-1])>=3))
 return hist.round(4).tolist(),int(cut.sum()),int(np.percentile(runs,90)) if runs else 0
def run_more(src,folder):
 refs={}
 for f in sorted(src.glob('*/*-??.png')):
  p,i=f.stem.split('-');dest=Path(folder)/(f.stem+'.json')
  if not dest.exists():continue
  a=json.loads(dest.read_text())
  if 'hist' in a[0]:continue
  if i not in refs:
   if i=='00':base=[cv.resize(cv.imread(str(P/f'koyomi-base-art-v1/art/{k*45:03}.png')),(362,543),interpolation=cv.INTER_AREA) for k in range(8)]
   else:
    b=cv.imread(str(P/f'koyomi-base-motion-art-v2/art/{i}.png'));base=[tile(b,k) for k in range(8)]
   refs[i]=[thumb(b,D[f'{i}-{k*45:03}']) for k,b in enumerate(base)]
  im=cv.imread(str(f))
  for k,z in enumerate(a):
   d=D[f'{i}-{k*45:03}'];img=tile(im,k)
   z['view']=faceclass(img,refs[i],k,d,z['shift'])
   z['hist'],z['size'],z['locks']=field(img,d,p,z['shift'])
   z['edge']=round(float((np.ptp(img,axis=2)[:,[0,-1]]>38).mean()),4)
  dest.write_text(json.dumps(a))
if __name__=='__main__':
 for s,f in [(V,'old'),(Path('raw'),'new'),(Path('extra'),'third')]:
  run(s,f);run_more(s,f)
 run(Path('fourthpng'),'fourth');run_more(Path('fourthpng'),'fourth')
 run(Path('finaltry'),'fifth');run_more(Path('finaltry'),'fifth')
