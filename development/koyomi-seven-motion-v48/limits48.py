"""Lower bounds only. Ignore all remaining poses, collisions and loads."""
import numpy as np
from scipy.optimize import linprog
m=np.loadtxt('bounds48.csv',skiprows=1,delimiter=',').reshape(2,303,9)
print('cases,allow_overshoot,minimum_peak_error')
for cases in [[0],[1],[0,1]]:
 for overshoot in (False,True):
  A=[];L=[]
  for r in m[cases]:
   D=np.eye(303,304)
   for h in [1,2]:
    D=np.diff(D,axis=0,prepend=np.zeros((1,304)))
    A.extend([D[1:],-D[1:]]);L.extend([r[1:,3+2*h],r[1:,4+2*h]])
   T=np.eye(303,304)[154:];T[:,-1]=0
   y=r[154:,3]-r[154:,2]
   A.extend([T.copy(),-T.copy()]);L.extend([y,-y])
   A[-1][:,-1]=-1
   if overshoot:A[-2][:,-1]=-1
  result=linprog(np.eye(304)[-1],np.vstack(A),np.concatenate(L),bounds=[(0,0)]+[(None,None)]*302+[(0,None)])
  assert result.success
  print('+'.join(str(int(x)) for x in m[cases,0,0]),overshoot,result.fun,sep=',')
