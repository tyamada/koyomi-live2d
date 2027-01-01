from render import *
import json,subprocess
metrics={}
idle=[view(0,0,j) for j in range(8)]
for i,n in enumerate(frames):
 for f in [0,n]:
  for j in range(8):assert np.array_equal(idle[j],view(i,ctrl(i,f),j))
metrics['idle_checks']=112
for f in range(221):
 p=pose(0,ctrl(0,f));assert p['head']==(0,54,0) and p['collar']==(0,111,0)
metrics['fixed_greeting_frames']=221
for f in range(301):
 u=ctrl(3,f);p=pose(3,u)
 assert p['hip'][0]==p['head'][0]
 for k in range(2):
  assert p['foot',k]==pose(3,0)['foot',k]
  assert abs(p['knee',k][0]-pose(3,0)['knee',k][0]-.54*u*15)<1e-9
metrics['weight_shift_frames']=301
metrics['left_right_holds']=[[i for i in range(301) if ctrl(3,i)==s] for s in [1,-1]]
if not Path('seven-v51.mp4').exists() or not Path('F1948.png').exists():
 print(metrics);quit()
v=c.VideoCapture('seven-v51.mp4')
assert int(v.get(c.CAP_PROP_FPS))==60
F=0;delta=0
while True:
 ok,a=v.read()
 if not ok:break
 assert a.shape==(1296,2304,3)
 cells=np.stack([a[111+577*(j//4):654+577*(j//4):2,113+572*(j%4):475+572*(j%4):2,0] for j in range(8)])
 if not F:ref=cells
 assert cells[:,:2].min()>190 and cells[:,-2:].min()>190 and cells[:,:,:2].min()>190 and cells[:,:,-2:].min()>190,F
 assert ((cells<184).sum(axis=(1,2))>1800).all()
 delta=max(delta,abs(cells[:,240:].astype(float)-ref[:,240:]).mean(axis=(1,2)).max())
 F+=1
assert F==2110
metrics['decoded']=F
metrics['views']=F*8
metrics['foot_region_max_mean_abs_blue_difference']=float(delta)
Path('checks.json').write_text(json.dumps(metrics,indent=2)+'\n')
print(metrics)
