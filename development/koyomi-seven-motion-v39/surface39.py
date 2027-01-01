from surface38 import *
import mesh as geo
# The forearm crosses the former depth pole during a wave.
# Keep the same angular origin on every ring throughout the movement.
def stable_tube(a,b,knots,n=14):
 u=geo.norm(b-a)
 axis=geo.X if len(knots)==6 and n==14 else (geo.Z if abs(u[2])<.91 else geo.X)
 s=geo.norm(np.cross(u,axis))
 z=np.cross(s,u)
 return geo.loft([(geo.mix(a,b,t),(r,r*d)) for t,r,d in knots],n,s,z)
geo.tube=stable_tube
