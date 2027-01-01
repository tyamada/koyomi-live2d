from run import *
import struct,hashlib
def check(v,t):
 e=t[:,[0,1,2]].ravel().astype(np.int64);f=t[:,[1,2,0]].ravel()
 a=e*len(v)+f;b=f.astype('int64')*len(v)+e
 a.sort();b.sort()
 return np.array_equal(a,b) and np.all(np.diff(a)>0) and (len(v)-len(e)//2+len(t)==2)
def clean(v,t):
 v=v.copy();t=t.copy()
 for count in range(50):
  z=areas(v,t);i=z.argmin()
  if z[i]>=1e-5:
   use,t=np.unique(t,return_inverse=True)
   return v[use],np.ascontiguousarray(t.reshape(-1,3),np.int32),count
  face=t[i];edge=np.linalg.norm(v[face]-v[np.roll(face,-1)],axis=1)
  done=False
  for j in np.argsort(edge):
   if edge[j]>.015:break
   a,b=face[j],face[(j+1)%3]
   if max(v[a,1],v[b,1])>=531.999:continue
   A=(t==a).any(1);B=(t==b).any(1)
   if len(np.intersect1d(t[A],t[B]))!=4:continue
   tri=t[A^B]
   def normal():
    x,y,z=v[tri].transpose(1,0,2)
    return np.cross(y-x,z-x)
   before=normal();orig=v[[a,b]].copy()
   v[[a,b]]=orig.mean(0)
   if (np.sum(before*normal(),axis=1)<=0).any():
    v[[a,b]]=orig;continue
   t=t[~(A&B)];t[t==b]=a;done=True;break
  if not done:
   # Enlarge the altitude of a sliver within its plane, keeping incident normals consistent.
   for j in np.argsort(-edge):
    a,b,c=np.roll(face,-j)
    if v[c,1]>=531.99:continue
    u=v[b]-v[a];d=v[c]-v[a]
    h=d-u*(d@u)/(u@u)
    if np.linalg.norm(h)==0:continue
    delta=h*(1.1e-5/z[i]-1)
    if np.linalg.norm(delta)>.003:continue
    tri=t[(t==c).any(1)]
    def normals():
     x,y,z1=v[tri].transpose(1,0,2)
     return np.cross(y-x,z1-x)
    before=normals();orig=v[c].copy()
    v[c]+=delta
    if (np.sum(before*normals(),axis=1)<=0).any():
     v[c]=orig;continue
    done=True;break
  if not done:break
 return None
def produce(x):
 s=build(x)
 v,t=geo(s);initial=areas(v,t).min()
 for tol in [.012,.025,.05,.09,.14,0,.18,.2]:
  q=s.simplify(tol) if tol else s
  if q.genus()!=0 or len(q.decompose())!=1 or q.volume()<=0:continue
  result=clean(*geo(q))
  if result is None:continue
  w,a,collapsed=result;area=areas(w,a).min()
  if area<1e-5:continue
  closed=check(w,a);hits=crossings(w,a)
  if not closed or hits:continue
  bottom=w[np.abs(w[:,1]-532)<1e-8]
  if len(bottom)!=4 or w[:,1].max()>532+1e-8:continue
  return w,a,[len(t),initial,tol,len(a),area,q.volume(),hits,int(not closed),collapsed]
 raise ValueError((initial,s.genus(),len(s.decompose()),len(bottom) if 'bottom' in locals() else -1))
if __name__=='__main__':
 start=time.time();memo={};errors=[];contact=None
 with open('mesh-audit.csv','w') as out,open('body.bin','wb') as dst:
  writer=csv.writer(out,lineterminator='\n')
  writer.writerow('motion,frame,raw_faces,raw_min_area,tolerance,faces,min_area,volume,crossings,open_edges,collapsed'.split(','))
  for name,m in data.items():
   for k,row in enumerate(m['samples']):
    x=np.reshape(row,(-1,7));key=x.tobytes()
    if key not in memo:
     try:v,t,stats=produce(x)
     except ValueError as err:
      errors.append((name,k,str(err)));continue
     pts=v[abs(v[:,1]-532)<1e-8];pts=pts[np.argsort(pts[:,0])]
     if contact is None:contact=pts
     assert np.allclose(contact,pts,atol=1e-8,rtol=0)
     memo[key]=(stats,struct.pack('<II',len(v),len(t))+v.astype('<f8').tobytes()+t.astype('<u2').tobytes())
    stats,buf=memo[key]
    writer.writerow([name,k/4,*stats])
    if k%4==0:dst.write(buf)
   out.flush();print(name,round(time.time()-start,1),len(memo),len(errors),errors[-1:],flush=True)
 Path('errors.json').write_text(json.dumps(errors))
 assert not errors
