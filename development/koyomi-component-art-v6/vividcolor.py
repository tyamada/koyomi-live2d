from pick import *
from select_views import read
def calibrate(k,z):
 p,i,a=k;ang=int(a)//45
 x,y=D[i+'-'+a.zfill(3)]['j'].get('C',[185,230])
 if i=='09':x=200
 ref=np.median([read(v,'skirt-00')[ang]['hist'] for v in ('old','new','third') if read(v,'skirt-00')],axis=0);ref/=ref.sum()
 arg=json.dumps(dict(x=x,y=y,ref=ref.tolist(),limit=limit(k),angle=a,id=i))
 return subprocess.check_output(['node','vivid.mjs','palette',arg],input=cv.imread(z['path']).tobytes())
if __name__=='__main__':
 for k in targets:
  if k[1] not in ('13','14') or k[0]!='skirt':continue
  for z in fits(k):
   if '-tv' not in z['path'] or z['palette']<=limit(k) or criteria(k,z)!='OK' or '-col' in z['path']:continue
   f=Path(z['path'].replace('.png','-col.png'))
   if f.exists():continue
   b=calibrate(k,z);f.write_bytes(b)
   q=assess(k,b);q['src']=z['src'];f.with_suffix('.json').write_text(json.dumps(q))
