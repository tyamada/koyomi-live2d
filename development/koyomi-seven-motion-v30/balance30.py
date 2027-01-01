import csv
def series(v):
 with open(f'loads{v}.csv') as f:
  return [r for r in csv.DictReader(f) if r['id']=='53']
a,b,c=map(series,(28,29,30))
assert len(a)==len(b)==len(c)==985
with open('balance30.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['tick','video_seconds','v28_left_pct','v29_left_pct','v30_left_pct','v30_minus_v29_pp'])
 for k,items in enumerate(zip(a,b,c)):
  assert all(int(r['tick'])==k for r in items)
  x,y,z=[float(r['left'])*100 for r in items]
  w.writerow([k,34.5+k/120,x,y,z,z-y])
for rows in a,b,c:
 print(min((float(r['left'])*100,r['tick']) for r in rows))
assert min(float(r['left']) for r in c)>=min(float(r['left']) for r in b)
