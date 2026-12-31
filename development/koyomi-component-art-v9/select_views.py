from compare import *
from collections import Counter,defaultdict
from functools import lru_cache
@lru_cache(None)
def read(src,key):
 f=Path(src)/(key+'.json')
 return json.loads(f.read_text()) if f.exists() else None
sources=['old','new','third','fourth','fifth']
names=['v2','A','B','C','D']
def costs(p,i,k,z):
 d=D[f'{i}-{k*45:03}'];n=len(d['j']);yaw=int(round(d['head'][3]/45))%8
 hair=p in ('bangs','back','side','clip')
 # Use direction-matched idle colors, with median across the 3 idle references.
 t=yaw if hair else k
 a=[read(s,p+'-00')[t] for s in sources[:3] if read(s,p+'-00')]
 hist=np.median([v['hist'] for v in a],axis=0)
 if hist.sum():hist/=hist.sum()
 refarea=np.median([v['size'] for v in a])
 v=np.array(z['hist']);hd=np.abs(v-hist).sum()/2
 if p=='clip':hd=float((z['size']>22)!=(yaw in (0,1,5,6,7)))
 if p=='bangs' and yaw==4:hd=float(z['size']>150)
 if p=='ribbon' and k in (3,4,5):hd=0
 h=0
 if p in ('bangs','side','back'):
  std={'bangs':[5,4,3,1,0,1,3,4],'side':[4,4,2,4,4,4,2,4],'back':[7,5,5,7,8,7,5,5]}[p][yaw]
  h=abs(z['locks']-std)
  if std>=2 and z['size']<max(100,refarea*.24):hd+=2
 m=z['mark'];e=[q[-1] for q in m.values()]
 weak=sum(q[2]<175 for q in m.values())
 wrong=int(z['view'][1]>.12)
 loss=1.7*z['offset']+.36*max(e or [35])+2.6*z['miss']+weak*.9+(230-z['contrast'])*.042+23*(1-z['iou'])+8*(1-z['face'])+9*z['view'][1]+wrong*5+13*z['color']+12*hd+2*h+z['edge']*120
 return dict(score=round(loss,4),palette=round(float(hd),4),lockdiff=h,weak=weak,wrong=wrong)
def decision(key,k):
 p,i=key.split('-');choices=[]
 for s in sources:
  r=read(s,key)
  if not r:continue
  z=r[k].copy();z.update(costs(p,i,k,z));z['source']=names[sources.index(s)];choices.append(z)
 b=choices[0]
 def ok(z):
  if z==b:return True
  if z['edge']>.015 or z['miss']>b['miss']+int(z['offset']+2<b['offset']) or z['wrong']>b['wrong']:return False
  if z['palette']>b['palette']+.29 or z['lockdiff']>b['lockdiff']+1:return False
  if z['iou']<b['iou']-.04 or z['face']<b['face']-.17:return False
  if z['weak']>b['weak'] and z['offset']+4>b['offset']:return False
  if z['palette']>.4>=b['palette'] and z['offset']+4>b['offset']:return False
  if z['lockdiff']>1>=b['lockdiff'] and z['offset']+4>b['offset']:return False
  if max((z['mark'][n][-1]-b['mark'][n][-1] for n in z['mark'].keys()&b['mark'].keys()),default=0)>2:return False
  if sum(v[-1]>10 for v in z['mark'].values())>sum(v[-1]>10 for v in b['mark'].values()):return False
  if max([v[-1] for v in z['mark'].values()]+[0])>max([v[-1] for v in b['mark'].values()]+[3])+2:return False
  return True
 return b,min(filter(ok,choices),key=lambda z:z['score'])
def main():
 records={f.stem:[decision(f.stem,k) for k in range(8)] for f in sorted(Path('old').glob('*.json'))}
 Path('records.json').write_text(json.dumps(records))
 for i in [0,1]:
  a=[r[i] for rows in records.values() for r in rows]
  m=np.array([q for v in a for q in v['mark'].values()])
  print(Counter(v['source'] for v in a),len(m),np.percentile(m[:,-1],[50,95,100]),sum(m[:,-1]>10),m[:,2].mean())
  print({key:round(sum(v[key] for v in a)/len(a),5) for key in 'offset contrast iou weak face wrong color lockdiff palette'.split()})
 x=sorted([(sum(r[1]['score'] for r in a)/8,key) for key,a in records.items() if read('new',key)],reverse=True)
 print(x[:10])
if __name__=='__main__':main()
