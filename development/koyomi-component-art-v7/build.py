from fit import *
def make(key):
 fallback=key in {tuple(t[:3]) for t in json.loads(Path('variants.json').read_text())}
 p,i,a=key;k=int(a)//45;d=D[i+'-'+a.zfill(3)]
 ref=cv.resize(cv.imread(str(P/f'koyomi-base-art-v1/art/{k*45:03}.png')),(362,543),interpolation=cv.INTER_AREA) if i=='00' else tile(cv.imread(str(P/f'koyomi-base-motion-art-v2/art/{i}.png')),k)
 b=old(key);im=cv.imread(str(B/b['src']))
 file,l=opts[key][0]['src'].split('#');g=tile(cv.imread(file),int(l))
 y,x=np.indices(im.shape[:2],dtype='f');X,Y,R,yaw=d['head'];stop=int(Y+1.85*R)
 def gray(m):return cv.cvtColor(m,cv.COLOR_BGR2GRAY)
 def flow(m):return cv.calcOpticalFlowFarneback(gray(m),gray(g),None,.5,4,13,5,5,1.2,0)
 def clip(m):return np.clip(m,0,1)
 fg=flow(im);fh=flow(ref)
 face=clip((1.24-np.hypot((x-X)/R,(y-Y-R*.25)/(R*1.15)))*5)*clip((stop-y)/14)
 if p in ('back','bangs','clip'):
  h,s,v=cv.split(cv.cvtColor(im,cv.COLOR_BGR2HSV))
  hair=((h>32)&(s>68)) if p!='clip' else ((h>15)&(s>130))
  face*=clip((cv.distanceTransform(np.uint8(~hair),2,5)-2)/4)
  fh=fg
 m=mask(im);interior=cv.distanceTransform(m,2,5)
 region=clip((y-stop)/6)*clip((interior-1)/2)
 C=d['j'].get('C',[180,235])[1]
 if p=='skirt':region*=clip((abs(y-C-55)-74)/8)
 if p=='socks':region*=clip((320-y)/10)
 dots=[];cuff=x*0
 for j,t in b['mark'].items():
  if b['st'][j]!='検出':continue
  u,v=t[:2];dots.append([u,v]) if (p!="skirt" or v<C-23 or v>C+87) and not (p=="back" and j=="N") else None;dist=np.hypot(x-u,y-v)
  region*=clip((dist-3.6)/2);face*=clip((dist-4)/4)
  if p=='cardigan' and j in 'Ww':cuff=np.maximum(cuff,clip((29-dist)/13))
  if p!='cardigan' and j in 'sS':cuff=np.maximum(cuff,clip((49-dist)/14))
 body=region.copy()
 if p=='cardigan':body*=clip((y-C-35)/10)
 # Local color bias from similarly colored areas only
 delta=ref.astype('f')-im.astype('f')
 valid=(np.linalg.norm(delta,axis=2)<100)&(mask(ref)>0)&(body>.2)
 def smooth(t):return cv.GaussianBlur(t,(0,0),1.2)
 correction=smooth(delta*valid[:,:,None])/(smooth(valid.astype('f'))[:,:,None]+.025)
 weights=body*valid*.86
 mix=region*(.09+.74*cuff)*clip((6-np.linalg.norm(fg,axis=2))/2)
 buf=im.tobytes()+g.tobytes()+np.dstack([fh,fg,face,mix,weights,correction]).astype('<f4').tobytes()
 best=None
 for fac,amt in [(1,1),(.78,.72),(.48,.45),(0,.55),(0,0)]:
  png=subprocess.check_output(['node','v.mjs' if fallback else 'finish.mjs',json.dumps([dots,fac,amt,stop,key==('cardigan','10','45'),[[*t[:2],.85] for j,t in b['mark'].items() if p=='cardigan' and j in 'Ww'],[[*b['mark'][j][:2],6.5 if key==('back','02','135') else 3.1] for j in json.loads(Path('protected.json').read_text()).get('-'.join(key),[])]])],input=buf)
  z=assess(key,png)
  if z['missing'] or z['light'] or z['iou']<b['iou'] or z['lockdiff']>b['lockdiff'] or p=='skirt' and z['palette']>b['palette']:continue
  rank=(min(0,z['face']-b['face'])-max(0,z['color']-b['color']),z['face']-2*z['color']+.009*amt)
  if best is None or rank>best[0]:best=rank,png,fac,amt,z
 if not best:return [*key,'FAIL']
 _,png,fac,amt,z=best
 fn='revised/'+'-'.join(key)+'.png';Path(fn).write_bytes(png)
 return [*key,file+'#'+l,fac,amt,fn,round(z['face']-b['face'],5),round(z['color']-b['color'],5)]
if __name__=='__main__':
 from multiprocessing.pool import ThreadPool
 Path('revised').mkdir(exist_ok=True)
 with ThreadPool(4) as pool:
  result=list(pool.imap(make,targets))
 Path('selection.json').write_text(json.dumps(result,indent=1))
 for t in result:print(*t[:3],*t[4:6],*t[-2:])
