from mixed import *
rows=[]
for path in sorted(Path('verified24').glob('*.csv')):
 records=list(csv.reader(path.open()))
 changed=False
 for rec in records:
  if not int(rec[6]):continue
  i,k=map(int,rec[:2])
  samples=json.load(open('finalposes/%d.json'%i))['samples']
  (a,c),(b,d)=map(key,[samples[k*4],samples[k*4+4]])
  _,_,p=test(a,b,left=c,right=d)
  missing=[labels[u]+'-'+labels[v] for u,v in zip(*(allowed&(p==0)).nonzero())]
  def at(x,y):return ((1-x)*a+x*b)*(1-y)+((1-x)*c+x*d)*y
  def validate(x,y,h):
   r=scanpair(((at(x,y),at(x,y+h)),(at(x+h,y),at(x+h,y+h))))
   if not any(r):
    rows.append([i,k,' '.join(missing),x,y,h,0,0,0])
    return
   assert h>1/64,(i,k,missing,x,y,r)
   for dx in [0,h/2]:
    for dy in [0,h/2]:validate(x+dx,y+dy,h/2)
  validate(0,0,1)
  print(i,k,missing,len(rows))
  rec[6]='0';changed=True
 if changed:
  with path.open('w') as f:csv.writer(f,lineterminator='\n').writerows(records)
with open('refined24.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('case frame connection time_start correction_start width degenerate unexpected unconfirmed'.split())
 w.writerows(rows)
