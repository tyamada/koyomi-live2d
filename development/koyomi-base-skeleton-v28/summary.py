import csv,statistics as st,itertools
a=list(csv.DictReader(open('comparison.csv')))
for k,rows in itertools.groupby(a,lambda x:x['action']):
 r=list(rows)
 if '復帰' in k:continue
 print(k,*(r[-1][f]for f in ['v27_max','v28_max','v27_lowest','v28_lowest','v28_margin']),sum(float(x['v28_margin']or -1)<0 for x in r))
b=[r for r in a if r['action'].startswith('急変')]
for group in [b,b[39::40]]:
 print([st.mean(float(x[f])for x in group)for f in ['v27_mean','v28_mean','v27_max','v28_max']])
print('ground',min(float(r['v28_lowest'])for r in a),max(float(r['v28_lowest'])for r in a),sum(float(r['v28_margin']or -1)<0 for r in b))
