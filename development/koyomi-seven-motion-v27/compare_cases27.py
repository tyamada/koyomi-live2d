import csv
versions=[25,26,27]
a,b,c=[list(csv.DictReader(open(f'summary{v}.csv'))) for v in versions]
cols=['min_left','max_left','max_load_step','max_wrist_step','margin','max_friction']
assert len(a)==len(b)==len(c)==72
with open('per-case27.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['id']+[f'{k}_{v}' for k in cols for v in ('v25','v26','v27','delta_vs25','delta_vs26')])
 for x,y,z in zip(a,b,c):
  assert x['id']==y['id']==z['id']
  w.writerow([x['id']]+[v for k in cols for v in (x[k],y[k],z[k],float(z[k])-float(x[k]),float(z[k])-float(y[k]))])
for k in cols:
 m=1 if k.startswith('max') else -1
 for base in [a,b]:
  d=[m*(float(y[k])-float(x[k])) for x,y in zip(base,c)]
  print(k,'vs',25 if base==a else 26,sum(t>1e-8 for t in d),sum(t< -1e-8 for t in d),max(d))
  if base==b or k not in ['margin','max_friction']:assert max(d)<=1e-8
