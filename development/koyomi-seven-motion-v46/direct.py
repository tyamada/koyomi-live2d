import sys
args=sys.argv[1:];sys.argv=sys.argv[:1]
import verify42 as v, numpy as np,json,csv
for a in args:
 x=np.array(json.load(open('pose'+a+'.json'))).reshape(-1,36,7)
 out=[]
 for name,z in zip(['explain','mixed'],(x[:457],x[457:])):
  last=None;d=[]
  for k in range(0,len(z),4):
   b=v.key(z[k])
   if last:
    err,h,s=v.scanpair((last,b))
    l,depth=v.bound(z[k-4:k,v.pairs].reshape(-1,2,7),z[k-3:k+1,v.pairs].reshape(-1,2,7))
    d.append([l,err,len(h),s])
   last=b
  out.append([name,a,len(d)*4,len(d),min(r[0] for r in d),*np.sum(np.array(d)[:,1:],0).astype(int)])
 with open('check'+a+'.csv','w') as f:csv.writer(f,lineterminator='\n').writerows(out)
 print(out,flush=True)
