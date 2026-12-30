"""Match the v29 replays to v28 and check unrounded values against v27."""
from pathlib import Path
import sys,csv
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../koyomi-base-skeleton-v28')
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
raw=read(Path('precision.csv'))
assert len(raw)==490
for name,keys,n,offset in [('reversal',['direction','cut'],454,0),('stress',['h','share','hz'],36,454)]:
    prev=read(root/(name+'.csv'))
    now=read(Path(name+'.csv'))
    assert len(now)==len(prev)==n
    targets=[]
    with open(name+'-paired.csv','w') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(keys+([] if offset else ['stop28','stop29'])+list(raw[0])[1:]+['marginTarget'])
        for i,(x,y) in enumerate(zip(prev,now)):
            p=raw[i+offset]
            key=[x[k] for k in keys]
            assert key==[y[k] for k in keys] and '/'.join(key)==p['case']
            if offset:
                assert int(y['outside'])==int(y['slipAt020'])==0
            else:
                assert 0<int(y['stop'])<=34 and y['stop']==x['stop']
            for t,r in [('margin',-1),('mu',1)]:
                a,b,c=[float(p[t+str(j)]) for j in (27,28,29)]
                assert abs(b-float(x[t]))<.0000501 and abs(c-float(y[t]))<.0000501
                assert (c-b)*r<=0,(key,t,b,c)
            target=float(p['margin28'])<float(p['margin27'])
            if target:
                targets.append(p['case'])
                assert float(p['margin29'])>=float(p['margin27'])
            out.writerow(key+([] if offset else [x['stop'],y['stop']])+list(p.values())[1:]+[int(target)])
    assert not targets
    print(name,n,'restored',targets)
