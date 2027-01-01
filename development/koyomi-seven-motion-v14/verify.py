import json,sys,csv
from pathlib import Path
import numpy as np,cv2
read=lambda p: json.loads(Path(p).read_text())
v4=Path(sys.argv[1] if len(sys.argv)>1 else '../koyomi-seven-motion-v4')
old=read(v4/'balance.json')['tracks']
n=0
for file in sorted(Path('motions').glob('*.json')):
 if '.motion3.' in file.name:continue
 curves=read(file.with_suffix('.motion3.json'))['Curves'][0]['Segments']
 tracks=read(file)['tracks']
 assert len(tracks)==8
 if file.stem=='balance':assert tracks==old
 for j,tr in enumerate(tracks):
  assert np.allclose(curves[::3],np.arange(len(tr))/30)
  assert tr[0]==old[j][0]==tr[-1]
  for p in tr:
   for k in ['La','Ra','Lfoot','Rfoot']:assert p[k]==old[j][0][k]
   assert all(np.isfinite(x).all() for x in p.values())
 n+=len(tr)-1
assert n==950
for row in csv.DictReader(open('checks.csv')):
 if row['version']=='v2':continue
 assert float(row['ankle_drift_px'])==float(row['width_change_px'])==0
 if row['min_left_pct']:
  assert 0<float(row['min_left_pct'])<=float(row['max_left_pct'])<100
  if row['motion']!='balance':assert 46<float(row['min_left_pct'])<=float(row['max_left_pct'])<54
 if row['min_side_margin_px']:assert float(row['min_side_margin_px'])>0
 if row['min_vertical_bw']:assert float(row['min_vertical_bw'])>0
assert read('pixels.json')['changed_pixels']==[0]*8
for video in ['seven.mp4','seven-rgb.mp4']:
 if not Path(video).exists() and 'rgb' in video:continue
 cap=cv2.VideoCapture(video);assert cap.get(cv2.CAP_PROP_FPS)==30
 for k in range(n):
  ok,img=cap.read();assert ok and img.shape==(1200,1448,3)
  if 'rgb' in video:
   foot=np.vstack([img[550:633],img[1104:1187]])
   if k==0:baseline=foot.copy()
   assert np.array_equal(foot,baseline)
 assert not cap.read()[0]
 print(video,n,'OK')
v5=Path(sys.argv[2] if len(sys.argv)>2 else '../koyomi-seven-motion-v5')
for f in [*Path('motions').glob('*.json'),Path('load.csv')]:
 assert f.read_bytes()==(v5/f).read_bytes()
assert Path('checks.csv').read_text()==(v5/'checks.csv').read_text().replace(',v5,',',v6,')
for hz,total in [('30',7656),('120',30456)]:
 r=[q for q in csv.DictReader(open('surfaces.csv')) if q['version']=='v6' and q['hz']==hz]
 assert len(r)==56 and sum(int(q['poses']) for q in r)==total
 for q in r:
  for field in ['outside','crossed','detached','hand_hidden_by_head','hand_hidden_by_sleeve','finger_overlap','thumb_overlap']:
   assert int(q[field])==0,(field,q)
  if int(q['hand_hand']):assert q['angle']=='90' and q['motion'] in ['greeting','explain']
print('v5 controls, coordinates and load unchanged. Surface checks passed.')
