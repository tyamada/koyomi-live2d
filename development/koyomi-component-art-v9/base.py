from details import *
from collections import defaultdict,Counter
B=P/'koyomi-component-art-v8'
F=P/'koyomi-component-art-v4'
def rows(name):return list(csv.reader((B/(name+'.csv')).open(encoding='utf-8-sig')))[1:]
vs={tuple(r[:3]):r for r in rows('views')}
js=defaultdict(dict);lost=defaultdict(list)
for r in rows('checked'):
 key=tuple(r[:3]);js[key][r[3]]=r
 if r[11]=='検出' and r[-1]!='検出':lost[key].append(r[3])
goal={tuple(r[:3]):float(r[6]) for r in rows("outline") if r[0]=="cardigan" and float(r[8])>float(r[6])}
targets=[("back","02","135")]+list(goal)
def src(key,col=4):
 p,i,a=key;s=vs[key][col];k=int(a)//45
 if s.startswith('final/'):return B/s,-1
 if '#' in s:
  f,k=s.split('#');return (P/'koyomi-component-art-v5' if f.startswith('draw') else F)/f,int(k)
 d={'v2':V,'R1':F/'pass1',**{k:P/'koyomi-component-art-v3'/v for k,v in zip('ABCD',['raw','extra','fourthpng','finaltry'])}}
 return d[s]/('hair' if p in ('clip','back','bangs','side') else 'uniform')/(p+'-'+i+'.png'),k
skirts={tuple(r[:3]):float(r[3]) for r in rows('skirt')}
v3={tuple(r[:3]):r[3] for r in list(csv.reader((F/'views.csv').open(encoding='utf-8-sig')))[1:]}
def ref3(key):
 p,i,a=key;s=v3[key]
 return {'v2':V,**{k:P/'koyomi-component-art-v3'/v for k,v in zip('ABCD',['raw','extra','fourthpng','finaltry'])}}[s]/'uniform'/('skirt-'+i+'.png'),int(a)//45
