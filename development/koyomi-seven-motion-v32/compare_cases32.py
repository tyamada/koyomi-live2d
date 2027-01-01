import csv
versions=[30,31,32]
a,b,c=[list(csv.DictReader(open(f'summary{v}.csv'))) for v in versions]
cols=['min_vertical','min_left','max_left','max_load_step','max_wrist_step','margin','max_friction']
assert len(a)==len(b)==len(c)==72
with open('per-case32.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['id']+[f'{k}_{v}' for k in cols for v in ('v30','v31','v32','delta_vs30','delta_vs31')])
 for x,y,z in zip(a,b,c):
  assert x['id']==y['id']==z['id']
  w.writerow([x['id']]+[v for k in cols for v in (x[k],y[k],z[k],float(z[k])-float(x[k]),float(z[k])-float(y[k]))])
for k in cols:
 m=1 if k.startswith('max') else -1
 for base in [a,b]:
  d=[m*(float(y[k])-float(x[k])) for x,y in zip(base,c)]
  print(k,'vs',30 if base==a else 31,sum(t>1e-8 for t in d),sum(t< -1e-8 for t in d),max(d))
  assert max(d)<=1e-8
