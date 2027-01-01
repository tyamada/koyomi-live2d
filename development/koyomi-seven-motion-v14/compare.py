from stance import correct,ref_shift,markers
from pathlib import Path
import sys,ctypes as ct,struct,json,csv,hashlib,base64,gzip
import cv2 as cv,numpy as np
v2,v4,v13=map(Path,['../koyomi-seven-motion-v2','../koyomi-seven-motion-v4','../koyomi-seven-motion-v13'])
data=json.loads(Path('samples.json').read_text())
idx,text=Path('frames.js').read_text().splitlines()
tracks=json.loads(idx.split('=',1)[1][:-1])
raw=gzip.decompress(base64.b64decode(text.split('"')[1]))
frames=[];pos=0
while pos<len(raw):
 n,m=struct.unpack_from('<II',raw,pos);pos+=8
 v=np.frombuffer(raw,'<f8',3*n,pos).reshape(n,3);pos+=24*n
 t=np.frombuffer(raw,'<u2',3*m,pos).astype(np.int32).reshape(m,3);pos+=6*m
 frames.append((v,t))
tri=ct.CDLL('./mask.dylib').filltri
tri.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p];tri.restype=None
def mask(im,threshold=224):
 fg=np.uint8(im.min(2)<threshold)
 cc,_=cv.findContours(fg,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)
 # preserve enclosed background between arms & body, retain all sizeable pieces
 n,l,st,_=cv.connectedComponentsWithStats(fg)
 return (l!=0)&(st[:,4][l]>30)
def iou(a,b):return float((a&b).sum()/(a|b).sum())
import zlib
old=list(csv.DictReader(open(v13/'results.csv')))
sheets=[];items=[];rows=[]
for row,d in enumerate(data):
 n=d['n'];src=v4/'art'/(n+'.png') if n in ('neutral','left','right') else v2/'src'/(n+'.png')
 sheets.append(src);art=cv.imread(str(src));sha=hashlib.sha256(src.read_bytes()).hexdigest()
 v,t=frames[tracks[d['i']][d['f']]]
 for j,view in enumerate(d['views']):
  prev=old[8*row+j];assert sha==prev['source_sha256'] and int(prev['angle'])==45*j
  x,y=j%4*362,j//4*543
  ref=mask(art[y:y+543,x:x+362])
  a=j*np.pi/4;x0=(view['Ra'][0]+view['La'][0])/2
  q=correct(v,1,j*45) if row==3 else v
  model=np.column_stack([x0+q[:,0]*np.cos(a)-q[:,2]*np.sin(a),q[:,1]])
  shift=ref_shift if (row,j)==(3,6) else np.zeros(2)
  # Evaluate at original illustration pixel centres, first as-is, then at the translated coordinates.
  def sample(delta):
   out=np.zeros((543,362),'uint8');points=np.ascontiguousarray(model-delta)
   tri(points.ctypes.data,t.ctypes.data,len(t),out.ctypes.data)
   return out.astype(bool)
  raw=sample(0);aligned=sample(shift)
  yy,xx=np.where(ref|aligned)
  assert xx.max()+shift[0]<362 and yy.max()+shift[1]<543
  r=dict(pose=prev['pose'],angle=j*45,frame=d['f'],art_dx=shift[0],art_dy=shift[1],model_dx=0,model_dy=0,v13=float(prev['art_v13']),raw=iou(ref,raw),aligned=iou(ref,aligned),source_sha256=sha)
  assert r['v13']==r['aligned']
  rows.append(r)
  b=ref.astype('uint8')+2*raw+4*aligned
  items.append([*shift,r['raw'],r['aligned'],base64.b64encode(zlib.compress(b.astype('uint8').tobytes(),9)).decode()])
with open('results.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rows)
print(rows[30])
dots=list(csv.DictReader(open('markers270.csv')))
for embedded in [False,True]:
 srcs=['data:image/png;base64,'+base64.b64encode(f.read_bytes()).decode() if embedded else str(f) for f in sheets]
 Path('standalone.html' if embedded else 'compare.html').write_text(Path('layout.html.in').read_text().replace('SOURCE_LIST',json.dumps(srcs)).replace('MEASUREMENTS',json.dumps(items)).replace('JOINTS',json.dumps(dots)))
