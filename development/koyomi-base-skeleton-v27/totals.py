import csv, statistics as st
def load(n):return list(csv.DictReader(open(n+'.csv')))
r=load('planted')[:320]
print('plant',min(float(x['v27_margin']or -1)for x in r),st.mean(float(x['v27_mean']) for x in r))
a=load('audit')
assert len(a)==5039 and all(r['blocked']==r['linear_blocked']=='0' for r in a)
print(min(float(x['ratio_min']) for x in a),max(float(x['ratio_max'])for x in a))
r=load('additional')
print('extra',len(r),[st.mean(float(x[f])for x in r)for f in r[0]],sum(int(x['planted_outside'])for x in r),sum(float(x['mean26'])>float(x['mean27'])for x in r))
