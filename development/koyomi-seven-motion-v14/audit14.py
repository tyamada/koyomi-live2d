from pathlib import Path
import numpy as np,csv,json
v13=Path('../koyomi-seven-motion-v13')
for f in [*Path('motions').glob('*.json'),*map(Path,'checks.csv load.csv contact.csv pairs.csv volumes.json report.json surfaces.csv'.split())]:
 assert f.read_bytes()==(v13/f).read_bytes(),f
r=lambda p:list(csv.DictReader(open(p+'.csv')))
d=r('distances');m=r('mesh-audit')
assert len(d)==len(m)==3807
assert all((a['motion'],a['frame'])==(b['motion'],b['frame']) for a,b in zip(d,m))
for k in list(d[0])[2:]:
 low=min(float(x[k]) for x in d)
 print(k,low);assert low>.4
for k in ['faces','min_area','tolerance','collapsed']:
 a=[float(x[k]) for x in m];print(k,min(a),max(a))
assert all(int(x['crossings'])==int(x['open_edges'])==0 for x in m)
for q in json.loads(Path('report.json').read_text()):
 assert q['after']['bad']==0
 print(q['id'],round(q['after']['margin'],3))
rows=r('results')
assert len(rows)==88 and all(q['aligned']==q['v13'] and float(q['model_dx'])==float(q['model_dy'])==0 for q in rows)
assert sum(x['raw']!=x['aligned'] for x in rows)==1
for k in ['v13','raw','aligned']:
 print(k,np.mean([float(x[k]) for x in rows]))
assert Path('camera.js').read_text().strip()==(v13/'camera.js').read_text().splitlines()[1]
side=r('side-audit')
assert len(side)==537 and all(int(q['crossings'])==0 and float(q['min_area'])>=1e-5 for q in side)
assert len(r('side-gaps'))==537 and all(min(float(z) for z in list(q.values())[2:])>.4 for q in r('side-gaps'))
assert len(r('projection'))==8 and all(float(q['max_drift'])==0 for q in r('projection'))
assert len(r('angles'))==10 and all(float(q['max_sole_drift'])==int(q['crossings'])==0 for q in r('angles'))
assert len(r('markers270'))==5 and float(next(q for q in r('markers270') if q['marker']=='E')['aligned_px'])<.01
assert all(float(q['aligned_px'])<.001 for q in r('markers270') if q['marker'] in ('A','K'))
shin=r('shin')
assert len(shin)==537 and np.max(np.ptp([[float(q['ankle_x']),float(q['ankle_y'])] for q in shin],axis=0))<1e-8
assert abs(float(shin[240]['v14_angle'])+2.62846234)<.001

assert all(abs(float(q['v13_angle'])-float(q['v14_angle']))<1e-8 for q in shin)
assert abs(float(next(q for q in r('markers270') if q['marker']=='A')['raw_px'])-47.174616)<1e-5
