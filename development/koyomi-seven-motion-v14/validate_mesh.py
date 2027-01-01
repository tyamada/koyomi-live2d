from compile_mesh import *
import base64,gzip,struct
idx,text=Path('frames.js').read_text().splitlines()
tracks=json.loads(idx.split('=',1)[1][:-1])
raw=gzip.decompress(base64.b64decode(text.split('"')[1]))
pos=0;frames=[];feet=None
while pos<len(raw):
 n,m=struct.unpack_from('<II',raw,pos);pos+=8
 v=np.frombuffer(raw,'<f8',3*n,pos).reshape(n,3);pos+=24*n
 f=np.frombuffer(raw,'<u2',3*m,pos).astype(np.int32).reshape(m,3);pos+=6*m
 assert np.isfinite(v).all() and f.max()<n and check(v,f) and areas(v,f).min()>=1e-5
 assert not crossings(v,f)
 assert v[:,1].max()==532
 bottom=v[v[:,1]==532];bottom=bottom[np.argsort(bottom[:,0])]
 if feet is None:feet=bottom
 assert np.array_equal(feet,bottom)
 frames.append((v,f))
rows=list(csv.DictReader(open('mesh-audit.csv')))
assert len(rows)==3807
for i,(name,d) in enumerate(data.items()):
 r=[q for q in rows if q['motion']==name]
 assert len(tracks[i])*4-3==len(r)==len(d['samples'])
 assert tracks[i][0]==tracks[i][-1]==tracks[0][0]
 for k,id in enumerate(tracks[i]):
  v,f=frames[id];q=r[4*k]
  assert len(f)==int(q['faces']) and abs(float(q['min_area'])-areas(v,f).min())<1e-10
 print(name,len(r),min(int(q['faces']) for q in r),max(int(q['faces']) for q in r))
print('validated',len(frames),feet)
folder=Path('obj');folder.mkdir(exist_ok=True)
for i,keys in enumerate([[0,48],[50],[29,60],[45,105],[42,116],[68],[54]]):
 name=list(data)[i]
 for f in keys:
  v,t=frames[tracks[i][f]]
  with (folder/f'{name}-{f:03}.obj').open('w') as out:
   out.write('# x left, y down, z forward. Units: reference pixels\n')
   np.savetxt(out,v,fmt='v %.17g %.17g %.17g')
   np.savetxt(out,t+1,fmt='f %d %d %d')
