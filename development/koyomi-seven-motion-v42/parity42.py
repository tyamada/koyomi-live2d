"""Compare every pair count, attachment witness and validity count on stress inputs."""
import csv,json,sys
from pathlib import Path
import numpy as np
import mixed
before=mixed.scan
from verify42 import fast,key
def compare(a,b,*args):
 mixed.scan=before
 x=mixed.test(a,b,*args)
 mixed.scan=fast
 y=mixed.test(a,b,*args)
 assert x[0]==y[0] and np.array_equal(x[1],y[1]) and np.array_equal(x[2],y[2])
 return y
def controls():
 a=np.array([[0,0,0],[2,0,0],[0,2,0],[.2,.2,-1],[.9,.2,-1],[.2,.9,-1]],float)
 b=a.copy();b[3:,2]+=3
 c=a.copy();c[3,2]=1
 d=a.copy();d[3:,2]=0
 ids=np.array([0,1],dtype='i')
 tri=np.arange(6,dtype='i').reshape(2,3)
 for v,w,hit in [(a,a,0),(b,b,0),(a,b,1),(c,b,1),(d,d,1)]:
  assert compare(v,w,tri,ids)[1][0,1]==hit
 # Empty, odd and even numbers of candidate boxes.
 for n in (0,1,2,3):
  compare(a,b,np.resize(tri,(n,3)).astype('i'),np.arange(n,dtype='i'))
def check(i):
 rows=json.loads(Path('final/%d.json'%i).read_text())['samples'][::4]
 a=key(rows[0]);hits=links=0
 for row in rows[1:]:
  b=key(row)
  bad,h,p=compare(a[0],b[0],mixed.t,mixed.part,a[1],b[1])
  assert bad==0 and not (h*~mixed.allowed).any() and p[mixed.allowed].all()
  hits+=int(h.sum());links+=int(p.sum())
  a=b
 return [i,len(rows)-1,hits,links]
if __name__=='__main__':
 controls()
 with open('parity42.csv','w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(['case','intervals','triangle_pair_count','attachment_count'])
  for i in range(96,102):w.writerow(check(i))
