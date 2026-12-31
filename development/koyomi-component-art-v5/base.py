from details import *
from collections import defaultdict,Counter
B=P/'koyomi-component-art-v4'
def rows(name):return list(csv.reader((B/(name+'.csv')).open(encoding='utf-8-sig')))[1:]
vs={tuple(r[:3]):r for r in rows('views')}
js=defaultdict(dict);lost=defaultdict(list)
for r in rows('checked'):
 key=tuple(r[:3]);js[key][r[3]]=r
 if r[11]=='検出' and r[-1]!='検出':lost[key].append(r[3])
skirts=[k for k,r in vs.items() if k[0]=='skirt' and float(r[-1])>float(r[14])]
targets=sorted(set(lost)|set(skirts))
def src(key,col=4):
 p,i,a=key;s=vs[key][col];k=int(a)//45
 if '#' in s:
  f,k=s.split('#');return B/f,int(k)
 d={'v2':V,'R1':B/'pass1',**{k:P/'koyomi-component-art-v3'/v for k,v in zip('ABCD',['raw','extra','fourthpng','finaltry'])}}
 return d[s]/('hair' if p in ('clip','back','bangs','side') else 'uniform')/(p+'-'+i+'.png'),k
