import csv
def series(v):
 with open(f'loads{v}.csv') as f:
  return [r for r in csv.DictReader(f) if r['id']=='53']
a,b,c=map(series,(27,28,29))
assert len(a)==len(b)==len(c)==985
with open('balance29.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['tick','video_seconds','v27_left_pct','v28_left_pct','v29_left_pct','v29_minus_v28_pp'])
 for k,items in enumerate(zip(a,b,c)):
  assert all(int(r['tick'])==k for r in items)
  x,y,z=[float(r['left'])*100 for r in items]
  w.writerow([k,34.5+k/120,x,y,z,z-y])
for rows in a,b,c:
 print(min((float(r['left'])*100,r['tick']) for r in rows))
assert min(float(r['left']) for r in c)>=min(float(r['left']) for r in b)
