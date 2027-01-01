import csv,json,numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix,vstack,hstack
from pathlib import Path
def reactions(p,idx,W,head=False,vertical=False):
 # Differentiate the floor moment and horizontal reaction with respect to trunk depth.
 M=[]
 def link(m,a,b=None):
  if not b:b=a
  r=lambda k:float(k in ('Rh','Lh','belt')) if head else 0 if k.endswith(('a','k')) or k=='Rw' else 1
  M.append((m,(p[a]+p[b])/2,(r(a)+r(b))/2))
 link(13,'head')
 for s in 'LR':
  for m,a,b in [(15,s+'s',s+'h'),(6,s+'h','belt'),(2.7,s+'s',s+'e'),(2.3,s+'e',s+'w'),(10,s+'h',s+'k'),(5.5,s+'k',s+'a')]:link(m,a,b)
  M.append((2,(p[s+'a']+np.array([(-26.22 if s=='R' else 26.28),532,17.5]))/2,0))
 g=9.81*(532-p['head'][0,1]+41)/1.60
 def dd(x):return np.diff(np.pad(x,((1,1),(0,0)),mode='edge'),2,axis=0)*14400
 total=torque=alpha=beta=F=0
 for m,q,r in M:
  acc=dd(q);f=m*(g-acc[:,1])
  F+=m*acc[:,idx];total+=f;torque+=f*q[:,idx]-m*acc[:,idx]*(532-q[:,1])
  alpha+=r*f;beta+=r*m*(532-q[:,1])
 if vertical:
  mass=sum(m for m,q,r in M)
  return total/(mass*g),-sum(m*r for m,q,r in M)*dd(W)/(mass*g)
 return torque/total,(alpha[:,None]*W-beta[:,None]*dd(W))/total[:,None],F/total,sum(m*r for m,q,r in M)*dd(W)/total[:,None]
