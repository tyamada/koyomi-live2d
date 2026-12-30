from pathlib import Path
import numpy as np,cv2 as c,csv,json,sys
from scipy.optimize import least_squares
root=Path(__file__).resolve().parent
src=Path(sys.argv[1] if len(sys.argv)>1 else root.parent/'koyomi-base-motion-art-v2')
def detect(a):
 b,g,r=a.astype(float).transpose(2,0,1)
 mask=(r<100)&(g<105)&(b-r>13)
 _,_,stats,cent=c.connectedComponentsWithStats(mask.astype('uint8'))
 points=[]
 for (x,y,w,h,count),(u,v) in zip(stats,cent):
  if not(3<=count<=128 and 2<=w<=14 and 2<=h<=14):continue
  t=np.arange(24)*np.pi/12
  q=max((a[np.rint(v+d*np.cos(t)).astype(int),np.rint(u+d*np.sin(t)).astype(int)].min(1)>183).mean() for d in np.arange(2,8,.5))
  if q>=.70 and count>=4 and .5<=w/h<=2:points.append([round(float(u),2),round(float(v),2)])
 return sorted(points,key=lambda p:(p[1],p[0]))
views={}
for i in range(1,18):
 img=c.imread(str(src/f'art/{i:02}.png'))
 for k in range(8):
  x=k%4*362;y=k//4*543;a=img[y:y+543,x:x+362]
  views[i,k]=a,detect(a)
if __name__=='__main__' and len(sys.argv)>2:
 for (i,k),(a,pts) in views.items():
  if i in map(int,sys.argv[2:]):print('%02d%d'%(i,k),' '.join('%d,%d'%(round(x),round(y)) for x,y in pts))
 quit()
L=(root/'labels.txt').read_text().split()
D={}
for ((i,k),(a,p)),line in zip(views.items(),L):
 assert len(line)==len(p),(i,k)
 D[i,k]={n:xy for n,xy in zip(line,p) if n!='-'}
for i in range(1,18):
 print(i,' '.join(n+str(sum(n in D[i,k] for k in range(8))) for n in 'NSsEeWwCHhKkAa' if sum(n in D[i,k] for k in range(8))<4))
manual={}
def add(i,k,**kw):
 D[i,k].update(kw)
 for n in kw:manual[i,k,n]=True
for k,xy in enumerate([(92,154),(96,154),(128,157),(246,155),(259,154),(244,155),(194,164),(98,155)]):add(1,k,E=xy)
add(2,0,S=[160,148],s=[208,148]);add(2,1,S=[144,148],s=[190,148]);add(2,3,s=[150,148],S=[196,148]);add(2,5,s=[151,152]);add(2,7,S=[147,151],s=[188,153])
add(3,0,S=[138,118],w=[171,134]);add(3,1,W=[157,135],w=[148,134]);add(3,6,w=[212,127]);add(3,7,W=[198,130],w=[183,129])
for k,xy in enumerate([(181,133),(164,132),(156,132),(179,126),(179,126),(158,128),(172,128),(180,131)]):add(16,k,N=xy)
for k,xy in enumerate([(180,118),(165,114),(166,111),(185,109),(179,112),(164,108),(170,109),(180,117)]):
 if 'N' not in D[13,k]:add(13,k,N=xy)
for k,xy in [(0,(142,121)),(1,(144,119)),(3,(209,120)),(4,(219,122)),(5,(200,120)),(6,(168,120))]:add(13,k,S=xy)
add(13,0,H=[139,248],K=[157,370],a=[207,484]);add(13,4,H=[221,250]);add(13,3,H=[213,244]);add(13,6,H=[180,250])
def skull(a):
 b,g,r=a.astype(float).transpose(2,0,1)
 m=((r>204)&(g>135)&(r-b>24)&(g-b>5)&(r-g>7)&(r-g<85)&(g-b<65)).astype('uint8')
 m[240:]=0
 d=c.distanceTransform(c.morphologyEx(m,c.MORPH_CLOSE,np.ones((11,11),np.uint8)),c.DIST_L2,5)
 _,_,_,(x,y)=c.minMaxLoc(d)
 yy,xx=np.where((m>0)&(np.abs(np.arange(m.shape[1])[None,:]-x)<47)&(np.arange(len(m))[:,None]<=y+13)&(np.arange(len(m))[:,None]>y-55))
 A=np.array([(u,np.min(yy[xx==u])) for u in np.unique(xx) if abs(u-x)<29])
 res=least_squares(lambda v:np.linalg.norm(A-v[:2],axis=1)-v[2],[x,y,34],bounds=([x-14,y-19,23],[x+14,y+20,48]),loss='soft_l1')
 return res.x
heads={key:skull(a) for key,(a,_) in views.items()}
heads[2,2]=np.array([171,95,31]);heads[2,6]=np.array([160,96,31])
def eyes(a,h):
 x,y,r=h
 b,g,red=a.astype(float).transpose(2,0,1)
 Y,X=np.indices(g.shape)
 mask=((X-x)**2+(Y-y)**2<1.53*r*r)&(Y>y-.23*r)&(Y<y+1.15*r)&(red<170)&(red>g+4)&(g<118)&(red>b+5)
 _,_,stats,cent=c.connectedComponentsWithStats(mask.astype('uint8'))
 return [np.round(pt,2) for (xx,yy,w,hh,s),pt in zip(stats[1:],cent[1:]) if s>21 and hh>=5 and w<=23 and hh<=26 and hh/w>.42 and hh/w<4]
eye={key:eyes(views[key][0],h) for key,h in heads.items()}
for key,n in [((6,2),1),((6,3),0),((6,4),0),((7,5),0),((7,7),2),((12,6),2),((14,6),1)]:eye[key]=eye[key][:n]
eye[9,1]=[[108,102],[132,98]];eye[9,7]=[[208,98],[232,100]]
eye[2,7]=[[169,108],[190,109]];eye[2,2]=[[146,106]];eye[11,2]=[[166,60]]
angles=np.arange(8)*np.pi/4
def rot(p):
 t,u,v=np.radians(p);C,S=np.cos(t),np.sin(t);b,d=np.cos(u),np.sin(u);e,f=np.cos(v),np.sin(v)
 return np.array([[C,0,-S],[0,1,0],[S,0,C]])@np.array([[1,0,0],[0,b,-d],[0,d,b]])@np.array([[e,-f,0],[f,e,0],[0,0,1]])
def pr(t):return np.array([[np.cos(t),0,-np.sin(t)],[0,-1,0]])
sc=np.ones(18);sc[[2,5,6,9,17]]=[.86,1.2,1.22,1.04,1.13]
def obs(i,k):
 h=heads[i,k]
 return (np.array(sorted(eye[i,k],key=lambda p:p[0]))-h[:2])/sc[i]
refs=[1,3,8,14,15]
def mids(i,k):return obs(i,k).mean(0)
cal={k:np.median([mids(i,k) for i in refs],axis=0) for k in [0,1,2,6,7]}
face=[];evidence=[];orient={}
for i in range(1,18):
 ks=[k for k in range(8) if eye[i,k]]
 q=min(range(-2,3),key=lambda q:sum(abs(len(eye[i,k])-[2,2,1,0,0,0,1,2][(k+q)%8]) for k in range(8)))
 def err(p,k):
  a=(k+q)%8;t=angles[k];xy=mids(i,k)
  center=np.array([0,-16,28.])
  if a in (2,6):center[0]=14 if a==2 else -14
  delta=pr(t)@(rot(p)-rot([q*45,0,0]))@center
  r=list(xy-cal.get(a,xy)-delta)
  if len(eye[i,k])==2:r.append(float(np.diff(obs(i,k)[:,1])[0])-(pr(t)@rot(p)@np.array([28,0,0]))[1])
  return r
 def solve(keys):
  return least_squares(lambda p:np.concatenate([err(p,k) for k in keys]),[q*45,0,0],loss='soft_l1',f_scale=2,bounds=([q*45-35,-40,-45],[q*45+35,80,45])).x
 p=solve(ks);orient[i]=p
 loo=np.array([solve([j for j in ks if j!=k]) for k in ks])
 face.append([i,len(ks),*p,*np.max(abs(loo-p),axis=0),np.sqrt(np.mean(np.concatenate([err(p,k) for k in ks])**2))])
 for k in range(8):
  evidence.append([i,k*45,*heads[i,k],len(eye[i,k]),json.dumps(np.asarray(eye[i,k]).tolist()),(k*45+p[0])%360,np.linalg.norm(err(p,k)[:2])*sc[i] if k in ks else ''])
np.set_printoptions(suppress=True,linewidth=160);print(np.round(face,2))
nodes='CNOSsEeWwHhKkAa'
# Parent chain originates at the belt centre.
parent=dict(zip(nodes[1:],'CNNNSsEeCCHhKk'))
lens=dict(zip(nodes[1:],[120,72,39,39,76,76,63,63,43,43,124,124,113,113]))
idx={n:j for j,n in enumerate(nodes)}
# Horizontal root is free for each view. Coordinates use Y up, Z toward the front.
proj=np.array([pr(t) for t in angles])
def fit(i):
 for k in range(8):D[i,k]['O']=heads[i,k][:2].tolist()
 pairs=[(k,n) for k in range(8) for n in D[i,k]]
 kk=np.array([k for k,n in pairs]);jj=np.array([idx[n] for k,n in pairs])
 target=np.array([D[i,k][n] for k,n in pairs])
 B=np.zeros((len(pairs)*2,58))
 for r,(k,n) in enumerate(pairs):
  B[2*r:2*r+2,42+k*2:44+k*2]=np.eye(2)
  if n!='C':B[2*r:2*r+2,3*idx[n]-3:3*idx[n]]=sc[i]*proj[k]
 def decode(x):return np.vstack(([0,0,0],x[:42].reshape(-1,3)))
 def vec(x):
  a=decode(x);return a[1:]-a[[idx[parent[n]] for n in nodes[1:]]]
 L=np.array(list(lens.values()))
 def res(x,w):
  a=decode(x);diff=(B@x-target.ravel())
  return np.r_[diff,(np.linalg.norm(vec(x),axis=1)-L)*w,(a[3]+a[4]-2*a[1])*.48,(a[9]+a[10]-[0,-30,0])*.5,(a[3]-a[4]+[77,0,0])*.45,(a[9]-a[10]+[80,0,0])*.5]
 x=np.linalg.lstsq(B,target.ravel(),rcond=None)[0]
 for w in [.6,3]:
  x=least_squares(lambda x:res(x,w),x,loss='soft_l1',f_scale=6,max_nfev=50).x
 free=decode(x);raw=np.linalg.norm(vec(x),axis=1)
 def skeleton(x):
  v=vec(x);v*= (L/np.maximum(1e-6,np.linalg.norm(v,axis=1)))[:,None]
  arr=[np.zeros(3)]
  for n,u in zip(nodes[1:],v):arr.append(arr[idx[parent[n]]]+u)
  return np.array(arr)
 def residual(z):
  a=skeleton(z);delta=a[jj]-free[jj]
  return np.r_[(np.einsum('ijk,ik->ij',proj[kk],a[jj])*sc[i]+z[42:].reshape(8,2)[kk]-target).ravel(),(a-free).ravel()*.42,(np.linalg.norm(vec(z),axis=1)-L)]
 z=least_squares(residual,x,loss='soft_l1',f_scale=6,max_nfev=24).x
 a=skeleton(z);offset=z[42:].reshape(8,2)
 pred=np.einsum('kij,nj->kni',proj,a)*sc[i]+offset[:,None,:]
 errors=np.linalg.norm(pred[kk,jj]-target,axis=1)
 print(i,round(np.mean(errors),2),[(k,n,round(e)) for (k,n),e in zip(pairs,errors) if e>24])
 return a,offset,pred,errors
sol={i:fit(i) for i in range(1,18)}
def length(u):return np.linalg.norm(u)
def stats(x):return [float(np.median(x)),float(np.percentile(x,95)),float(max(x))]
def write(name,fields,data):
 with (root/(name+'.csv')).open('w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(fields.split());w.writerows([[round(float(x),4) if isinstance(x,(float,np.floating)) else x for x in row] for row in data])
write('face','pose views yaw_right pitch_down roll_to_right max_loo_yaw max_loo_pitch max_loo_roll residual_normalized',face)
write('eyes','pose deg skull_x skull_y radius eye_count eye_xy implied_yaw center_error_px',evidence)
names={int(r[5][4:6]):r[1] for r in list(csv.reader((src/'views.csv').open()))[1:]}
eRows=[];obsRows=[];ext=[];sizes=[];limbs=[];sample={}
for (i,k),(a,_) in views.items():
 j=D[i,k];p=sol[i][2][k];b,g,r=a.astype(float).transpose(2,0,1)
 y,x=np.where(a.min(2)<175)
 row=[i,k*45,int(x.max()-x.min()+1),int(y.max()-y.min()+1),sc[i]]
 for u,v in ['Ss','Hh','Kk','Aa','NC','SE','se','EW','ew','HK','hk','KA','ka']:
  z=length(np.subtract(j[u],j[v])) if u in j and v in j else ''
  row.append(z)
  if z!='' and i in [12,13,14,15] and k in [0,4]:sample.setdefault(u+v,[]).append(z)
 sizes.append(row)
 errors=[]
 for n,est in zip(nodes,p):
  found=n in j
  er=length(est-j[n]) if found else ''
  if found:errors.append(er)
  obsRows.append([i,k*45,n,('skull' if n=='O' else 'manual' if (i,k,n) in manual else 'dot') if found else 'projected',*j.get(n,['','']),*est,er])
  if n not in 'WwAa' or not found:continue
  # measure visible glove or shoe reach in that projection
  m=((r>130)&(r-g>58)&(b-g>-22)) if n.isupper() else ((b>80)&(b-r>56)&(g-r>48)&(r<105))
  isfoot=n in "Aa"
  if not isfoot:
   if i==8 and k==3:continue
   if not n.isupper():m=m&(g<188)
   _,lab,ss,_=c.connectedComponentsWithStats(m.astype("uint8"))
   x0,y0=np.rint(j[n]).astype(int);ids=np.unique(lab[max(0,y0-17):y0+18,max(0,x0-17):x0+18]);ids=[q for q in ids if q and 60<ss[q,4]<2400]
   if not ids:continue
   m=lab==max(ids,key=lambda q:ss[q,4])
  yy,xx=np.where(m);v=np.c_[xx,yy]-j[n];d=np.linalg.norm(v,axis=1)
  isfoot=n in 'Aa'
  ok=(d<72*sc[i])&(d>9)&((v[:,1]>4) if isfoot else True)
  if ok.sum()<55:continue
  v=v[ok];d=d[ok];tip=np.median(v[d>=np.percentile(d,97)],axis=0)
  if length(tip)<14:continue
  ext.append([i,k*45,n,*j[n],*(tip+j[n]),length(tip)])
 eRows.append([i,k*45,len(errors),*stats(errors)])
write('reach','pose deg joint x y color_edge_x color_edge_y projected_reach_px',ext)
write('dimensions','pose deg width_px height_px scale shoulders hips knees ankles trunk R_upper L_upper R_fore L_fore R_thigh L_thigh R_shin L_shin',sizes)
write('joints','pose deg joint source x y fit_x fit_y error_px',obsRows)
write('errors','pose deg points median_px p95_px max_px',eRows)
print('neutral',[(n,round(np.median(v),1)) for n,v in sample.items()])
print('all',stats([r[-1] for r in obsRows if r[-1]!='']))
def unit(x):return x/max(length(x),1e-9)
def axis(t):return np.array([np.sin(t),0,np.cos(t)])
def round3(a):return np.round(a,6).tolist()
poses=[];edges={};jangles=[];segments=[]
for i,(a,offset,pred,errors) in sol.items():
 xyz={n:a[idx[n]] for n in nodes};pa=parent.copy()
 def child(n,p,v):
  xyz[n]=xyz[p]+np.array(v);pa[n]=p
 child('spine','C',xyz['N']*.4);child('chest','spine',xyz['N']*.42);pa['N']='chest'
 child('neck','N',(xyz['O']-xyz['N'])*.38);pa['O']='neck'
 child('nose','O',rot(orient[i])@np.array([0,-24,34]))
 child('crown','O',rot(orient[i])@np.array([0,34,0]))
 for side in [str.upper,str.lower]:
  S,E,W,H,K,A=map(side,'SEWHKA')
  for n0,n1,n2 in [(S,E,W),(H,K,A)]:
   flex=np.degrees(np.arccos(np.clip(unit(xyz[n1]-xyz[n0])@unit(xyz[n2]-xyz[n1]),-1,1)))
   jangles.append([i,n1,flex])
  seg=[(int(d/45),np.array([u-x,v-y])/sc[i]) for j,d,n,x,y,u,v,_ in ext if j==i and n==W]
  g=unit(xyz[W]-xyz[E])
  if i==3:g=unit([1 if W=='W' else -1,.55,0])
  if i==8 and W=='W':g=unit([-1,.06,.3])
  if i==16 and W=='W':g=unit([1,.52,0])
  if i==9:g=unit([0,-1,0])
  if seg:
   def hand(v):return np.r_[np.concatenate([pr(angles[k])@unit(v)*54-t for k,t in seg]),(unit(v)-g)*15,length(v)-1]
   g=unit(least_squares(hand,g,loss='soft_l1',f_scale=5).x)
  child(side('P'),W,g*25);child(side('F'),side('P'),g*29)
  pitch=28 if (i==4 and A=='A') or (i==10 and A=='a') or (i==11 and A=='A') else 0
  foot=rot([6 if A=='A' else -6,pitch,0])
  child(side('B'),A,foot@[0,-45,-12]);child(side('T'),side('B'),foot@[0,0,58])
 for n,m in pa.items():
  l=length(xyz[n]-xyz[m]);edges.setdefault(n,[m,float(l)])
  assert edges[n][0]==m and abs(edges[n][1]-l)<1e-5
  segments.append([i,m,n,l,*unit(xyz[n]-xyz[m])])
 poses.append(dict(id=i,title=names[i],scale=sc[i],positions={n:round3(v) for n,v in xyz.items()},headDegrees=round3(orient[i]),offsets=round3(offset),measured=[D[i,k] for k in range(8)],errors=[r[2:] for r in eRows if r[0]==i]))
write('segments','pose parent child length dx dy dz',segments)
write('flexion','pose joint bend_from_straight_deg',jangles)
data=dict(source='koyomi-base-motion-art-v2',axes='X character left, Y up, Z forward',units='normalized illustration px',edges=edges,poses=poses)
(root/'skeleton.json').write_text(json.dumps(data,ensure_ascii=False,indent=1,allow_nan=False)+'\n')
(root/'data.js').write_text('const model='+json.dumps(data,ensure_ascii=False,allow_nan=False)+';\n')
