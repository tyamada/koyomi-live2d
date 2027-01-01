from mixed import *
def key(row):
 x=np.reshape(row,(-1,7))
 v,u,s=make(row)
 # Ease the chin upward when head and torso converge during a bow.
 h=x[0,:3]*.5+x[0,3:6]*.5
 # Give the tip a small projection while retaining the original base.
 normal=x[1,3:6]-h
 normal/=np.linalg.norm(normal)
 root=owner==1
 v[root]+=np.clip(1+(v[root]-x[1,3:6])@normal/3.4,0,1)[:,None]*normal*.85
 chest=x[4,:3]
 d=np.linalg.norm(chest-h)
 w=np.clip((85-d)/3.5,0,1)
 w=w*w*(3-2*w)
 v[owner==0,1]-=w*2.5*np.clip((v[owner==0,1]-h[1]-12)/20,0,1)**2
 assert np.array_equal(t,u) and np.array_equal(v[sole],frames[0][0][sole])
 return v,correct(v,amplitude(x))
