from math import *
import numpy as np
frames=[220,228,268,300,344,300,240]
starts=[0,250,508,806,1136,1510,1840]
def ease(u):
 u=max(0,min(1,u));return u**3*(10-15*u+6*u*u)
def ctrl(i,f):
 r=lambda a,b:ease((f-a)/(b-a))
 if i==3:return r(9,78)-2*r(96,199.2)+r(213,285)
 if i==4:return -r(0,84)+2*r(112,232)-r(260,344)
 if i==6:return .5-.5*cos(pi*(f/108 if f<=108 else (240-f)/132))
 a,b=[(0,96),(0,100),(0,120),(),(),(74,136)][i]
 return r(a,b)-r([124,128,148,0,0,162][i],222 if i==5 else frames[i])
def pose(i,u):
 g,e,b,s,t,m,h=[u if i==k else 0 for k in range(7)]
 # X to character left, depth positive forward. Hip counter-travel during bow.
 x=15*s
 p={'hip':(x,244+1.1*s*s, -38*b),'chest':(x,158+14*b-2*h,9*b+2*h),
    'collar':(x,111+24*b-2*h,38*b),'head':(x,54+38*b-.7*h,73*b)}
 for k,d in enumerate((-1,1)):
  loose=max(0,-d*s)
  p['foot',k]=(26*d,480,0)
  p['knee',k]=(23*d+x*.54,369-1.6*loose,6*loose-16*b)
  p['shoulder',k]=(x+39*d,119+19*b-2*h,32*b)
  v=g if not k else 0
  q=e if not k else 0
  a=(x+d*(51+12*v-15*b),194-23*v+11*b-1.1*h,10*b+42*v+6*q)
  p['elbow',k]=a
  angle=2.91*v+2.005*q
  reach=sin(angle)*62
  p['wrist',k]=(a[0]+d*(14*(1-v-q)-29*b+.65*reach-19*v-16*q),
    a[1]+62*cos(angle)+5*b+4*v+4*q, a[2]+.76*reach-16*v-12*b)
 return p
