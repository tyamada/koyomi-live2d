import numpy as np,os,json
from pathlib import Path
src=Path(os.environ['Y17'])
a=np.loadtxt(src/'measurements.csv',delimiter=',',skiprows=1)
b=np.loadtxt('bow.csv',delimiter=',',skiprows=1)
assert np.array_equal(a[16:24,2],b[:,0])
out={}
for key,j in [('rgb',3),('r21',5),('r22',7)]:
 data=a[:,[4,9,12]].copy()
 data[16:24]=b[:,[9+(j-3)//2,j,j+1]]
 data[:,1:]=abs(data[:,1:]-a[:,[7,10]])
 out[key]={'bow':data[16:24].mean(0).round(5).tolist(),'all':data.mean(0).round(5).tolist()}
print(out)
Path('results.json').write_text(json.dumps({'columns':['iou_percent','waist_mae_px','hem_mae_px'],'other64':'r17 unchanged',**out},indent=2)+'\n')
