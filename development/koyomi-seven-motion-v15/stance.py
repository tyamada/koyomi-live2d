"""Measure the reference coordinate offset from the idle ankle."""
import numpy as np,json,csv
from mesh import profile
from pathlib import Path
idle,_,_,pose=json.load(open('samples.json'))[:4]
markers={r['joint']:np.array([float(r['x']),float(r['y'])]) for r in csv.DictReader(open('joints.csv')) if r['pose']=='09' and r['degrees']=='270' and r['source']=='marker'}
def center(k):return profile(np.array([pose['p']['R'+k.lower()]]),1)[0,[2,1]]
view=idle['views'][6]
origin=np.array([(view['Ra'][0]+view['La'][0])/2,0.])
idle_ankle=origin+np.array(idle['p']['Ra'])[[2,1]]
ref_shift=idle_ankle-markers['A']
offset=-ref_shift
upper=np.array([-47.,-3.])-offset
knee=markers['K']-center('K')-origin-offset
ky=center('K')[1]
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
def project_side(v,amount=1.):
 return correct(v,amount)[:,[2,1]]+origin
if __name__=='__main__':
 Path('calibration.js').write_text('const calibration='+json.dumps([upper.tolist(),knee.tolist(),ky])+';\n')
