from mesh import *
import ctypes as ct,sys
scan=ct.CDLL('./scan.dylib').inspect
scan.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int]
def crossings(v,t):return scan(v.ctypes.data,t.ctypes.data,len(t))
def test():
 v=np.array([[0,0,0],[2,0,0],[0,2,0],[1,1,1],[1,0,-1],[.2,.2,0],[3,0,0],[4,0,0],[3,1,0],[0,0,1]],np.float64)
 for face,result in [([3,4,6],1),([6,7,8],0),([5,6,8],1),([0,5,8],1),([1,0,5],1),([1,0,9],0),([0,9,3],0),([0,3,4],1)]:
  assert crossings(v,np.array([[0,1,2],face],np.int32))==result,face
test()
def geo(s):
 m=s.to_mesh64();v=np.ascontiguousarray(m.vert_properties,dtype='d');t=np.ascontiguousarray(m.tri_verts,dtype=np.int32)
 return v,t
def areas(v,t):
 x,y,z=v[t].transpose(1,0,2)
 return np.linalg.norm(np.cross(y-x,z-x),axis=1)/2
if __name__=='__main__':
 start=time.time()
 for name,d in data.items():
  for i in [0,len(d['samples'])//4,len(d['samples'])//2]:
   s=build(np.reshape(d['samples'][i],(-1,7)))
   v,t=geo(s);q=s.simplify(.012);w,a=geo(q)
   print(name,i,len(t),areas(v,t).min(),areas(w,a).min(),crossings(w,a),q.genus(),len(q.decompose()))
 print(time.time()-start)
