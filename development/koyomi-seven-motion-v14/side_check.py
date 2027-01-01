from compile_mesh import *
from stance import correct,amplitude
records=[];memo={};strength=[]
for k,row in enumerate(data['thanks']['samples']):
 x=np.reshape(row,(-1,7));amt=amplitude(x);key=x.tobytes()
 if key not in memo:
  v,t,_=produce(x);q=correct(v,amt)
  assert np.array_equal(v[v[:,1]>=480],q[v[:,1]>=480])
  assert check(q,t)
  hits=crossings(q,t)
  memo[key]=(hits,areas(q,t).min(),np.max(np.linalg.norm(q-v,axis=1)))
  if k==240:
   with open('side270.obj','w') as f:
    np.savetxt(f,q,fmt='v %.17g %.17g %.17g')
    np.savetxt(f,t+1,fmt='f %d %d %d')
 records.append([k/4,amt,*memo[key]])
 if k%4==0:strength.append(amt)
with open('side-audit.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('frame amount crossings min_area max_displacement'.split());w.writerows(records)
Path('strength.js').write_text('const bowStrength='+json.dumps(strength)+';\n')
print(len(records),np.max(records,0),np.min(records,0))
assert not any(z[2] for z in records)
