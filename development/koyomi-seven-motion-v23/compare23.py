import csv
a,b=[list(csv.DictReader(open(f))) for f in ['base.csv','latency.csv']]
assert len(a)==len(b)==138
for grp in ['single','middle','last']:
 for field in ['one_px','target_one_px']:
  L=[]
  for i,j in zip(a,b):
   assert i['case']==j['case'] and i['event']==j['event'] and j['first_change']=='1'
   if ('single' if int(i['case'])<48 else 'middle' if i['until_superseded'] else 'last')==grp:
    L.append((int(i[field] or 999),int(j[field] or 999),i['case']))
  print(grp,field,len(L),sum(x>y for x,y,k in L),sum(x==y for x,y,k in L),[(x,y,k) for x,y,k in L if x<y][:8],sum(y for x,y,k in L if y<999))
