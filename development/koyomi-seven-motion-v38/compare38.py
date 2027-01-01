import csv
def read(f):
 with open(f) as h:return list(csv.DictReader(h))
a=read('legacy38.csv')[64:]
b=read('stress37.csv')
assert len(a)==len(b)==64
with open('comparison38.csv','w') as h:
 w=csv.writer(h,lineterminator='\n')
 w.writerow('case metric planned37 stream38 delta'.split())
 for i,(r,s) in enumerate(zip(b,a)):
  assert int(r['case'])==i==int(s['case'])-64
  for k in ['left_min','left_max','support_margin','vertical_min','friction_max','wrist_step','load_step','velocity_change']:
   w.writerow([i,k,r[k],s[k],float(s[k])-float(r[k])])
