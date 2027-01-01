from mesh import *
import sys
from stance import correct,amplitude
side="--side" in sys.argv
def gaps(x):
 h,c,l,a,b=shape(x)
 if side:
  def move(w):return w.warp_batch(lambda v:correct(v,amplitude(x)))
  c=move(c)
  h,l,a,b=[[move(w) for w in group] for group in [h,l,a,b]]
 groups=[[ (w,y) for w in side for y in [c,l[0],l[2]]] for side in [b,a[1::2]]]+[[(l[0],l[2])],[(b[0],b[1])],[(h[0],c)],[(y,z) for y in b+a[1::2] for z in h],[(z,w) for z in [b[0],a[0],a[1]] for w in [b[1],a[2],a[3]]]]
 return [min(w.min_gap(y,15) for w,y in g) for g in groups]
step=int(sys.argv[1]) if len(sys.argv)>1 and not side else 1
memo={}
with open('side-gaps.csv' if side else 'distances.csv','w') as out:
 w=csv.writer(out,lineterminator='\n');w.writerow('motion frame handsBody foreBody thighs palms skullBody headArms oppositeArms'.split())
 for n,d in data.items():
  if side and n!="thanks":continue
  r=[]
  for k,v in enumerate(d['samples'][::step]):
   x=np.reshape(v,(-1,7));key=x.tobytes()
   if key not in memo:memo[key]=gaps(x)
   g=memo[key];w.writerow([n,k*step/4,*g]);r.append(g)
  print(n,np.min(r,0).round(3),np.argmin(r,0)*step,flush=True)
