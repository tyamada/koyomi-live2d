from details import *
def measure(key,k,img):
 p,i=key.split('-');d=D[f'{i}-{45*k:03}']
 if i=='00':
  base=[cv.resize(cv.imread(str(P/f'koyomi-base-art-v1/art/{u*45:03}.png')),(362,543),interpolation=cv.INTER_AREA) for u in range(8)]
 else:
  b=cv.imread(str(P/f'koyomi-base-motion-art-v2/art/{i}.png'));base=[tile(b,u) for u in range(8)]
 z=score(base[k],img,d,p)
 z['view']=faceclass(img,[thumb(b,D[f'{i}-{u*45:03}']) for u,b in enumerate(base)],k,d,z['shift'])
 z['hist'],z['size'],z['locks']=field(img,d,p,z['shift'])
 z['edge']=round(float((np.ptp(img,axis=2)[:,[0,-1]]>38).mean()),4)
 return z
def mixed():
 results={}
 for f in Path('.').glob('batch*/ref.json'):
  for name,group in json.loads(f.read_text()).items():
   src=f.parent/('out_'+name+'.png')
   if not src.exists():continue
   cache=f.parent/(name+'.json')
   if not cache.exists():
    im=cv.imread(str(src))
    if im is None:continue
    cache.write_text(json.dumps([measure(key,k,tile(im,l)) for l,(key,k,y) in enumerate(group)]))
   for l,((key,k,y),z) in enumerate(zip(group,json.loads(cache.read_text()))):
    results.setdefault((key,k),[]).append((str(src)+'#'+str(l),z))
 return results
