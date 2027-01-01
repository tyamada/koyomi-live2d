import numpy as np
upper=np.array([0.10124738494869234, -0.37000000000000455])
knee=np.array([-0.4995784052049146, -0.029828093023297697])
ky=357.8598280930233
def amplitude(row):
 return float(np.clip((row[0,5]-6.5)/(106.146275-6.5),0,1))
def factor(angle):
 a=max(0,1-abs((angle-270+180)%360-180)/45)
 return a*a*(3-2*a)
def correct(v,amount=1.,angle=270):
 y=v[:,1];out=v.copy()
 for axis,high,mid in zip([2,1],upper,knee):
  out[:,axis]+=amount*factor(angle)*np.interp(y,[320,ky,475],[high,mid,0])
 return out
