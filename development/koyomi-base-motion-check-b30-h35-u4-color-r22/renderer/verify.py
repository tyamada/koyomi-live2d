from metrics import *
import metrics,json
root=Path(os.environ['Y17'])
metrics.k=3
art=list(isolate(c.imread(str(sorted((Z/'art').glob('*png'))[2])),True))
precise=[];out=[];targets={};cut=[]
for pair,directions in enumerate([(0,4),(1,7),(2,6),(3,5)]):
 readers=[c.VideoCapture(str(path)) for path in [root/f'view-{pair}.mp4',Path(os.environ['Y21'])/f'play-{pair}.mp4',Path(f'play-{pair}.mp4')]]
 for j in range(150):
  imgs=[r.read()[1] for r in readers]
  assert all(a.shape==(1080,1920,3) for a in imgs)
  if j!=75 and pair!=3:continue
  for x,d in zip((480,1440),directions):
   if j!=75 and d not in (3,5):continue
   a,m,_=art[d]
   samples=[next(isolate(im[195:974,x-260:x+260],False)) for im in imgs]
   row=[d*45,j+300,*[v for b,n,h in samples for v in (*fit(b)[:2],h)]]
   out.append(row)
   if j!=75:continue
   ratios=[100*(m&n).sum()/(m|n).sum() for b,n,h in samples]
   assert ratios[2]>=ratios[1]
   precise.append([d*45,*ratios])
   scores=[iou(m,n) for b,n,h in samples]
   waist,hem=fit(a)[:2]
   cut.append([d*45,waist,hem,*row[2:4],*row[5:7],*row[8:10],*scores])
   if d in (3,5):
    idy=1;center=(waist,hem)[idy]
    panels=[]
    for b,label in zip([a,samples[1][0],samples[2][0]],['ART','r21','r22']):
     block=np.full((390,540,3),(55,39,43),np.uint8)
     value=fit(b)[idy]
     block[60:380,10:530]=c.resize(b[center-80:center+80,170:430],(520,320),interpolation=c.INTER_NEAREST)
     c.putText(block,f'{label}    {45*d} deg     y = {value} px',(22,40),0,.86,(245,245,245),2,16)
     for u in [12,484]:c.line(block,(u,220),(u+43,220),(0,160,245),2)
     panels.append(block)
    targets[d]=np.hstack(panels)
 for r in readers:r.release()
c.imwrite('detail.png',np.vstack([targets[3],targets[5]]))
with open('windows.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['deg','frame']+[k+'_'+v for k in ('rgb','r21','r22') for v in ('waist','hem','height')]);w.writerows(out)
with open('bow.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['deg','art_waist','art_hem']+[k+'_'+v for k in ('rgb','r21','r22') for v in ('waist','hem')]+['rgb_iou','r21_iou','r22_iou']);w.writerows(sorted(cut))
a=np.array(sorted(cut));assert (a[:,11]>=a[:,10]).all()
for i in (5,7):
 err=abs(a[:,i:i+2]-a[:,1:3]);print(i,err.mean(0),a[:,10+(i-5)//2].mean())
assert (abs(a[:,7:9]-a[:,1:3])<=abs(a[:,5:7]-a[:,1:3])).all()
assert a[3,8]==431 and a[5,8]==421 and a[7,7]==302 and a[2,8]==429
for deg in (135,225):
 b=np.array(out);b=b[b[:,0]==deg,2:]
 print(deg,'step',abs(np.diff(b,axis=0)).max(0),'MAE vs RGB',abs(b[:,3:]-np.tile(b[:,:3],2)).mean(0))
np.savetxt('iou.csv',sorted(precise),delimiter=',',header='deg,rgb,r21,r22',comments='',fmt=['%d','%.9f','%.9f','%.9f'])
# Verify the 149 adjacent pairs without smoothing the measured coordinates.
back=np.array(out);back=back[back[:,0]==225]
assert np.array_equal(back[:,1],np.arange(300,450))
steps=np.abs(np.diff(back[:,[3,6,9]],axis=0))
assert steps[:,2].max()<=4
np.savetxt('steps.csv',np.column_stack([back[:-1,1],back[1:,1],steps]),delimiter=',',fmt='%d',header='from,to,rgb,r21,r22',comments='')
pair=back[110:112]
assert np.array_equal(pair[:,1],[410,411])
assert np.all(pair[:,3]==429) and np.array_equal(pair[:,3],pair[:,9])
assert np.array_equal(pair[:,4],pair[:,10])
for d in [135,225]:
 block=np.array(out);block=block[block[:,0]==d]
 for index in [2,3]:
  assert abs(block[:,index]-block[:,index+6]).sum()<=abs(block[:,index]-block[:,index+3]).sum()
