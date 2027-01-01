import json,csv,base64,gzip,struct
from pathlib import Path
from mesh import profile,arm_profile
from stance import correct,ref_shift,project_side,origin,markers,amplitude,idle_ankle
from mesh import data
strength=json.loads(Path("strength.js").read_text().split("=")[1].strip()[:-1])
import numpy as np
d=json.load(open('samples.json'))[3]
origins=np.array([(v['Ra'][0]+v['La'][0])/2 for v in d['views']])
Path('camera.js').write_text('const baseCamera='+json.dumps([[x,0] for x in origins])+';'+chr(10))
idx,text=Path('frames.js').read_text().splitlines()
ids=json.loads(idx.split('=',1)[1][:-1])[2]
raw=gzip.decompress(base64.b64decode(text.split('"')[1]))
frames=[];pos=0
while pos<len(raw):
 n,m=struct.unpack_from('<II',raw,pos);pos+=8
 frames.append(np.frombuffer(raw,'<f8',3*n,pos).reshape(n,3));pos+=24*n+6*m
with open('projection.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['camera','degrees','frames','max_drift','xmin','xmax','ymin','ymax'])
 for j,(ox,oy) in enumerate([[x,0] for x in origins]):
  a=(j%8)*np.pi/4;matrix=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0]]).T

  feet=[];lo=[];hi=[]
  for k,i in enumerate(ids):
   v=correct(frames[i],strength[k],45*(j%8));xy=v@matrix+[ox,oy]
   q=v[v[:,1]==532];feet.append(q[q[:,0].argsort()]@matrix+[ox,oy])
   lo.append(xy.min(0));hi.append(xy.max(0))
  drift=np.ptp(feet,axis=0).max();x,y=np.min(lo,0);X,Y=np.max(hi,0)
  assert drift==0 and x>0 and y>0 and X<361 and Y<542
  w.writerow(['fixed',45*(j%8),len(ids),drift,x,X,y,Y])
def angle(p):
 x,y=p['A']-p['K']
 return np.degrees(np.arctan2(x,y))
def pose_at(k):
 v=np.reshape(data['thanks']['samples'][k],(-1,7))
 a=amplitude(v)
 old={};new={};base={}
 for key,pos in [('S',v[13,:3]),('E',v[15,:3]),('W',v[15,3:6]),('K',v[10,:3]),('A',v[10,3:6])]:
  p=pos[None].copy()
  if key=='E' or key=='S' or key=='W':p=arm_profile(p,a,True)
  else:p=profile(p,a)
  new[key]=project_side(p,a)[0]
  old[key]=new[key]-ref_shift
 return old,new
old,new=pose_at(240)
with open('markers270.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['marker','art_x','art_y','aligned_art_x','aligned_art_y','model_x','model_y','raw_dx','raw_dy','raw_px','aligned_dx','aligned_dy','aligned_px'])
 for k in 'SEWKA':
  ref=markers[k];aligned=ref+ref_shift;raw_diff=new[k]-ref;err=new[k]-aligned
  w.writerow([k,*ref,*aligned,*new[k],*raw_diff,np.linalg.norm(raw_diff),*err,np.linalg.norm(err)])
with open('shin.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['frame','v13_angle','v14_angle','ankle_x','ankle_y'])
 for k in range(537):
  x,y=pose_at(k);w.writerow([k/4,angle(x),angle(y),*y['A']])
  assert np.linalg.norm(y['A']-idle_ankle)<1e-5
assert abs(angle(markers)-angle(new))<.001
