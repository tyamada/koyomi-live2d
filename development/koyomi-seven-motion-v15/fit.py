from measure import *
obs={};est={}
for l in open('labels.txt'):
 k,t=l.split();assert len(t)==len(dots[k]),(k,t,dots[k])
 obs[k]={n:v for n,v in zip(t,dots[k]) if n!='-'}
base=[
 dict(N=(180,117),S=(142,120),s=(218,120),E=(128,194),e=(232,194),W=(110,255),w=(250,255),C=(180,233),H=(140,248),h=(220,248),K=(157,370),k=(202,370),A=(154,482),a=(206,482)),
 dict(N=(166,113),S=(143,120),s=(203,117),E=(134,191),e=(216,191),W=(117,251),w=(233,253),C=(160,230),H=(137,245),h=(200,244),K=(155,367),k=(190,369),A=(156,476),a=(199,481)),
 dict(N=(166,112),s=(182,120),e=(183,194),w=(178,256),C=(145,230),h=(163,248),k=(171,370),a=(178,484)),
 dict(N=(186,108),s=(149,119),S=(211,120),e=(138,193),E=(221,193),w=(117,254),W=(237,253),C=(188,229),h=(147,246),H=(214,244),k=(162,368),K=(202,368),a=(160,485),A=(208,481)),
 dict(N=(180,112),s=(142,121),S=(219,120),e=(128,195),E=(233,195),w=(108,255),W=(253,255),C=(180,234),h=(140,249),H=(221,249),k=(157,372),K=(203,372),a=(154,484),A=(206,484)),
 dict(N=(166,109),s=(140,121),S=(203,121),e=(132,194),E=(213,195),w=(114,254),W=(237,255),C=(165,230),h=(137,248),H=(206,249),k=(148,370),K=(188,371),a=(144,485),A=(187,487)),
 dict(N=(170,110),S=(167,120),E=(164,195),W=(165,258),C=(201,234),H=(180,250),K=(172,371),A=(162,485)),
 dict(N=(181,117),S=(145,120),s=(203,120),E=(131,195),e=(213,195),W=(112,256),w=(234,255),C=(187,234),H=(144,249),h=(211,249),K=(155,371),k=(192,372),A=(146,485),a=(188,481))]
extra={'073':dict(N=(178,110)),'076':dict(W=(154,109)),'094':dict(s=(132,112),S=(221,112)),'093':dict(w=(145,267)),'095':dict(H=(163,228)),'096':dict(H=(114,221)),'097':dict(s=(217,123)),'106':dict(N=(160,116)),'115':dict(s=(118,117)),'112':dict(N=(184,114),C=(166,230))}
for k,im in images.items():
 guess=extra.get(k,{}) if k in obs else base[int(k[-1])]
 q=obs.setdefault(k,{})
 for n,(x,y) in guess.items():
  matches=[v for v in dots[k] if np.linalg.norm(np.subtract(v,(x,y)))<10]
  if matches:q[n]=min(matches,key=lambda v:np.linalg.norm(np.subtract(v,(x,y))));continue
  a=im[y-10:y+11,x-10:x+11];b,g,r=a.astype(float).transpose(2,0,1)
  _,l,stats,cs=cv.connectedComponentsWithStats(((r<125)&(g<135)&(b-r>9)).astype('uint8'))
  for j,(_,_,w,h,m) in enumerate(stats[1:],1):
   u,v=cs[j]
   if 3<=m<=70 and 2<=w<=10 and 2<=h<=10 and 4<=u<=16 and 4<=v<=16:
    t=np.arange(32)*np.pi/16
    light=max((a[np.rint(v+d*np.sin(t)).astype(int),np.rint(u+d*np.cos(t)).astype(int)].min(1)>157).mean() for d in np.arange(2,4.5,.25))
    if light>=.45:q[n]=[round(x+u-10,2),round(y+v-10,2)]
 # unmatched entries use the estimates below
# audit
for p in P[5:]:
 for j in range(8):
  k=p+str(j)
  for n,(x,y) in base[j].items():
   if n in obs[k]:continue
   a=images[k][y-10:y+11,x-10:x+11]
   _,_,stats,cs=cv.connectedComponentsWithStats((a.max(2)<103).astype('uint8'))
   for i,(_,_,w,h,count) in enumerate(stats[1:],1):
    u,v=cs[i]
    if 4<=count<=70 and 2<=w<=10 and 2<=h<=10 and 3<u<17 and 3<v<17:
     obs[k][n]=[round(x-10+u,2),round(y-10+v,2)]
# Individually read partially occluded or low contrast centres, separate from automatic labels.
manual={'076':{'W':[154,112]},'094':{'s':[132,112]},'096':{'H':[114,221]},'115':{'s':[132,116]},'092':{'C':[175,219]},'097':{'s':[217,123]},'091':{'S':[123,129]}}
for k,q in manual.items():obs[k].update(q)
for k,q in obs.items():
 for n,m in [('S','N'),('s','N'),('E','e'),('H','h')]:
  if n in q and m in q and np.linalg.norm(np.subtract(q[n],q[m]))<4:print('check',k,n,m)
names='NSsEeWwCHhKkAa'
def head(im):
 b,g,r=im.astype(float).transpose(2,0,1)
 Y,X=np.where(((r-b>23)&(r-g>8)&(g>125)&(r>167))[:108])
 top=Y.min()
 # Exclude hands, ears and neck when computing the skull centre.
 xx=X[(Y>top+12)&(Y<top+37)]
 return [float(np.median(xx)),float(top+41)]
def write(name,rows):
 with open(name+'.csv','w') as o:csv.writer(o,lineterminator='\n').writerows(rows)
data={};measure=[['pose','degrees','width','height','head_x','head_y','shoulder_span','upper_R','fore_R','upper_L','fore_L','torso','thigh_R','shin_R','thigh_L','shin_L','yellow_edge_y']]
table=[['pose','degrees','joint','x','y','source']];xyz=[['pose','joint','x','y_down','z_front','n_views','rms_horizontal']]
for p in P:
 keys=[p+str(j) for j in range(8)]
 Q=[obs[k] for k in keys];angle=np.arange(8)*np.pi/4
 for k,q in zip(keys,Q):q['O']=head(images[k])
 C=np.array([q['C'] if 'C' in q else np.mean([q[n] for n in 'Hh' if n in q],0)-[0,16] for q in Q])
 R=np.stack([np.cos(angle),-np.sin(angle)],1)
 pred=[{} for _ in keys]
 for n in names+'O':
  ix=[j for j,q in enumerate(Q) if n in q and not (p=='08' and j==3 and n in 'EeWw')]
  y=np.array([Q[j][n] for j in ix])-C[ix]
  X,Z=np.linalg.lstsq(R[ix],y[:,0],rcond=None)[0]
  Y=np.median(y[:,1]);xyz.append([p,n,X,Y,Z,len(ix),np.mean((R[ix]@[X,Z]-y[:,0])**2)**.5])
  for j in range(8):pred[j][n]=(C[j]+[R[j]@[X,Z],Y]).round(3).tolist()
 for j,k in enumerate(keys):
  q=Q[j];z=pred[j]
  if j in [2,6]:
   for n in 'SEWHKA':
    near=n.lower() if j==2 else n;far=n if j==2 else n.lower()
    if far not in q and near in q and not (n in 'EW' and p in ('07','08')) and not (n in 'KA' and p in ('10','11')):z[far]=q[near]
  if p=='09':
   for n in 'Ww':
    if n not in q and j in [3,4,5]:
     e=q.get('E' if n=='W' else 'e',z['E' if n=='W' else 'e'])
     z[n]=[.78*e[0]+.22*z[n][0],e[1]+66]
  # hidden joint constraints
  if p=='09':
   if j==1:z['S']=[123,129]
   if j==3:z.update(S=[160,123],E=[178,194],W=[182,262])
   if j==5:z.update(s=[158,121],e=[125,192],w=[132,260])
   for n in 'Hh':
    if n not in q and j not in (2,6):
     z[n]=(np.array(q['C'])+[(-1 if n=='H' else 1)*37*np.cos(angle[j])+12*np.sin(angle[j]),16]).tolist()
  if p=='08' and j==2:z['E']=[147,194]
  if p=='07' and j==6:z.update(e=[181,194],w=[182,256])
  if p in ['12','13','14','15','exhale','inhale']:
   for n,xy in base[j].items():
    if n not in q:z[n]=list(xy)
  if p=='11' and j==2:z.update(C=[166,231],E=[159,196])
  f={**z,**q}
  if p=='08' and j==3:
   # In the drawing the reaching glove is on the teal sleeve. Mirror the arm vectors across the shoulders to keep the right arm active.
   for n in 'EeWw':
    other=q[n.swapcase()];f[n]=[q['S'][0]+q['s'][0]-other[0],other[1]]
  a=images[k];B,G,T=a.astype(int).transpose(2,0,1);mask=a.min(2)<167
  y,x=np.where(mask);edge=np.where(((T>190)&(G>135)&(G-B>35)&(T-B>70)).sum(1)[:205]>=10)[0]
  def dist(s):return round(float(np.linalg.norm(np.subtract(f[s[0]],f[s[1]]))),3)
  measure.append([p,j*45,np.ptp(x)+1,np.ptp(y)+1,*q['O'],*[dist(n) for n in ['Ss','SE','EW','se','ew','NC','HK','KA','hk','ka']],int(edge.max()) if len(edge) else ''])
  for n in names:table.append([p,j*45,n,*f[n],'reflected' if p=='08' and j==3 and n in 'EeWw' else 'manual' if n in manual.get(k,{}) else 'marker' if n in q else 'estimated'])
  data[k]=dict(raw=q,points=f,edge=int(edge.max()) if len(edge) else 184)
write('anthropometry',measure);write('joints',table);write('depth',xyz)
write('sources',[['sheet','sha256']]+[[p,hashlib.sha256(sheet(p).read_bytes()).hexdigest()] for p in P])
Path('landmarks.js').write_text('const art='+json.dumps(data,separators=(',',':'))+';\nif(typeof module!=="undefined")module.exports=art\n')
