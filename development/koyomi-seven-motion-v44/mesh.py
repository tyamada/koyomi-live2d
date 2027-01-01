from pathlib import Path
from functools import lru_cache
import numpy as np,json,time,csv
import manifold3d as md
from manifold3d import Manifold as M

width=json.loads(Path('widths.json').read_text())
names=json.loads(Path('neutral44.json').read_text())['parts']
def W(k,y):
 a,b,c,d=width[k][str(y)]
 return np.array([(.28*a+.72*c),(.42*b+.58*d)])*.5
def cross3(a,b):
 return np.array([a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]])
def norm(v):return v/np.linalg.norm(v)
X,Y,Z=np.eye(3)
def mix(a,b,t):return a+(b-a)*t
@lru_cache(None)
def pattern(n,N):
 i=np.arange(n);k=np.arange(N-1)[:,None]*n
 a=(k+i).ravel();b=(k+(i+1)%n).ravel()
 t=np.vstack([np.stack([a,a+n,b],1),np.stack([b,a+n,b+n],1)])
 ends=np.stack([np.zeros(n-2,dtype=int),i[1:-1],i[2:]],1)
 ang=i*2*np.pi/n
 return np.cos(ang),np.sin(ang),np.ascontiguousarray(np.vstack([t,ends,(ends+(N-1)*n)[:,::-1]]),np.uint64)
def loft(rows,n=20,side=X,depth=Z):
 c,s,t=pattern(n,len(rows))
 center=np.array([r[0] for r in rows])
 sizes=np.array([r[1] for r in rows])
 v=center[:,None,:]+(sizes[:,0,None]*c)[:,:,None]*side+(sizes[:,1,None]*s)[:,:,None]*depth
 return M(md.Mesh64(np.ascontiguousarray(v.reshape(-1,3)),t))
def tube(a,b,knots,n=14):
 u=norm(b-a);s=norm(cross3(u,Z if abs(u[2])<.91 else X));z=cross3(s,u)
 return loft([(mix(a,b,t),(r,r*d)) for t,r,d in knots],n,s,z)
def oval(c,r):
 return M.sphere(1,12).scale(tuple(r)).translate(tuple(c))
def union(parts):return M.batch_boolean(parts,md.OpType.Add)
def shape(row):
 p=dict(zip(names,row))
 h=(p['skull'][:3]+p['skull'][3:6])/2
 shoulder=p['neck'][3:6]
 hip=p['waist'][3:6]
 yaw=norm(p['nose'][:3]-h-5*Y)
 # Match the reference skull more closely than the collision capsule.
 down=norm(Y-yaw*yaw[1]);lateral=cross3(down,yaw)
 jaw=np.linalg.norm(p['jaw'][3:6]-p['jaw'][:3])-5
 bow=np.clip(yaw[1]/.68,0,1)
 headrows=[(h-41*down,[5,6])]
 for y in [14,20,32,46,55,65,74,83,89]:
  r=W('head',y)
  if y>=65:r[0]=min(r[0],32 if y==65 else 29 if y==74 else 22 if y==83 else 15)
  r+=bow*np.array([2.,2.])
  headrows.append((h+(y-51+jaw*max(0,y-65)/32)*down+max(0,y-55)*.22*yaw,r))
 headrows.append((h+(42+jaw)*down+8*yaw,[8,9]))
 head=[loft(headrows,24,lateral,yaw),oval(p['nose'][3:6],(3.4,3.2,3.4)),tube(h,shoulder,[(0,10,1),(.73,10.5,1),(.94,13,1),(1.12,15,1)])]
 for s in [-1,1]:head.append(oval(h+s*32*lateral+13*down,(5.4,8,5)))
 def body(y):
  v=(y-119.4)/127.9
  return mix(shoulder,hip,v)
 trunk=[(body(103),[13,12]),(body(110),[30,17])]
 for y in (120,136,150,170,185,200,210,220,230,236):
  r=W('body',y)+np.array([1.,.5])
  c=body(y)
  if y in (136,150,170):c+=Z*4;r+=p['chest'][6]-29
  if y>=200:c-=Z*(y-200)*.18
  trunk.append((c,r))
 trunk.extend([(hip-5*Z,[45,30]),(hip+12*Y-5*Z,[45,28]),(hip+20*Y-5*Z,[36,21]),(hip+25*Y-5*Z,[14,10])])
 core=loft(trunk,24)
 legs=[];arms=[];hands=[]
 for l,s in [('R',-1),('L',1)]:
  K=p[l+'shin'][:3];A=p[l+'shin'][3:6]
  K=K-s*5.3*bow*X
  H=p[l+'thigh'][:3].copy();H[2]-=4
  leg=[(H-Y*13,[11,13]),(H,[20,24])]
  for y in [260,275,292,310,330,350]:
   r=W('leg',y)+[.9,0]
   c=mix(H,K,(y-247)/123)
   c[0]=hip[0]*(370-y)/123+K[0]*(y-247)/123+s*max(25, r[0]+1.2)*(370-y)/123
   if y<=310:
    c[0]=hip[0]+s*(25 if y<=292 else 24)
   else:
    c[0]=mix(hip[0]+s*24,K[0],(y-310)/60)
   adjust=bow*min(1,max(0,(y-275)/35))*max(0,(370-y)/60)
   c[0]-=s*3.6*adjust;r[0]-=1.3*adjust
   leg.append((c,r))
  leg.append((K,[15.3,16.5]))
  for y in (390,405,425,450,470):
   c=mix(K,A,(y-370)/110)
   c[0]+=s*1.7*np.sin((y-370)*np.pi/110)
   c[2]-=5*np.sin((y-370)*np.pi/110)
   c[0]-=s*2*bow*np.sin((y-370)*np.pi/110)
   leg.append((c,W('leg',y)+[.45,.35]))
  leg.extend([(A,[9.8,11.8]),(A+10*Y,[10,13]),(A+21*Y+3*Z,[11.6,18]),(A+33*Y+4*Z,[12,19]),(A+40*Y+4*Z,[8,12])])
  legs.append(loft(leg,18))
  # Closed shoe with two invariant support points.
  legs.append(support(tuple(p[l+'sole'])))
  S,E=p[l+'upper'][:3],p[l+'fore'][:3];B=p[l+'fore'][3:6]
  shift=s*X*max(0,62-s*(B[0]-hip[0]))*np.clip((B[1]-230)/20,0,1)*np.clip((26-B[2])/12,0,1)
  B=B+shift
  sleeve=W('sleeve',140)
  arm=tube(S,E,[(-.15,5,1),(-.1,10,1),(0,13,1.05),(.22,sleeve[0]+4.3,sleeve[1]/16),(.42,13,1),(.48,12,1),(.51,10,1),(.78,9.8,1),(1,9,1),(1.08,6,1)])
  fore=tube(E,B,[(-.09,7,1),(0,10,1),(.25,11,1),(.5,10,1),(.87,7.7,1),(1.06,7,1)])
  arms.extend([arm,fore])
  if l=="R":
   from rings43 import build
   hands.append(build(p,B,shift))
   continue
  end=p[l+'palm'][3:6]+shift
  hand=[tube(B,end,[(-.22,5,.8),(0,7.3,.82),(.68,9.5,.72),(1,10,.7),(1.25,8,.68)],16)]
  for finger in ['digit0','digit1','digit2','digit3','thumb']:
   q=p[l+finger];a,b=q[:3]+shift,q[3:6]+shift;r=q[6]
   hand.append(tube(a,b,[(-.14,r*.87,1),(0,r,1),(.48,r*.98,1),(.95,r*.84,1),(1.05,r*.55,1)],10))
  hands.append(union(hand))
 # Fit the vertical profile around fixed ankles. Blend with forward head excursion.
 strength=np.clip((h[2]-6.5)/(106.146275-6.5),0,1)
 if strength>0:
  def adjust(v):
   return profile(v,strength)
  def apply(group):return [part.warp_batch(adjust) for part in group]
  head,core,legs=apply(head),core.warp_batch(adjust),apply(legs)
  arms=[w.warp_batch(lambda v:arm_profile(v,strength,i<2)) for i,w in enumerate(arms)]
  hands=[w.warp_batch(lambda v:arm_profile(v,strength,i==0)) for i,w in enumerate(hands)]
 return head,core,legs,arms,hands
def reference_profile(v,strength):
 y=v[:,1]
 a=v.copy()
 a[:,1]-=strength*np.interp(y,[70,140,245,370,480],[7,10,11,12,0])
 a[:,2]-=strength*np.interp(y,[70,140,245,370,480],[2,2,2,0,0])
 return a
def contour(a,strength):
 y=a[:,1].copy()
 a[:,2]+=strength*np.interp(y,[60,120,180,275,315,358,415,478],[-1.1,0,0,0,-4.5,0,-3.7,0])
 a[:,0]*=1+.01*strength*np.interp(y,[60,120,190,245,315,358,415,478],[4,5,6,4.9,-2.4,1.4,-6,0])
 a[:,1]+=strength*np.interp(y,[60,120,205,275,315,358,415,478],[-1.4,0,0,0,-.4,0,3.4,0])
 return a
def profile(v,strength):
 return contour(reference_profile(v,strength),strength)
def arm_profile(v,strength,right):
 a=reference_profile(v,strength)
 if right:
  y=v[:,1]
  a[:,1]-=strength*np.interp(y,[119,135,211,279,310],[0,2.4,.7,.45,.45])
  a[:,2]+=strength*np.interp(y,[135,211,279],[0,5,4.35])
 return contour(a,strength)

@lru_cache(maxsize=4)
def support(coords):
  foot=np.array(coords);center=(foot[3:6]+foot[:3])/2
  rings=[(center-19*Y-11*Z,[9,11]),(center-12*Y-8*Z,[12,22]),(center-5*Y-2*Z,[13,30]),(center+3*Y,[14,33]),(center+10*Y,[14,32]),(center+13*Y,[11,28])]
  ca,sa,_=pattern(20,6)
  xyz=np.vstack([c+ca[:,None]*a*X+sa[:,None]*b*Z for c,(a,b) in rings]+[foot[:3]+14*Y,foot[3:6]+14*Y])
  return M.hull_points(xyz)
