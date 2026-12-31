from score6 import *
import subprocess
def assess(key,b):
 p,i,a=key;k=int(a)//45
 img=cv.imdecode(np.frombuffer(b,np.uint8),1)
 z=measure(p+'-'+i,k,img);z.update(costs(p,i,k,z));s=check(key,z['mark']);z.update(st=s,light=z['weak'],lost=sum(u!='検出' for u in s.values()),max=max([z['mark'][j][-1] for j,u in s.items() if u=='検出'] or [0]))
 z['missing']=''.join(j for j,r in js[key].items() if r[-1]=='検出' and s[j]!='検出')
 return z
