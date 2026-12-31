from details import *
from select_views import costs
from collections import Counter,defaultdict
v3=Path(os.getenv('V3',P/'koyomi-component-art-v3'))
def table(name):
 with (v3/name).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
views=table('views.csv');joints=table('checked.csv')
jobs=json.loads(Path('jobs.json').read_text())
prev=defaultdict(dict);pos=defaultdict(set)
for row in joints:
 p,i,k,j=row[:4];key=p+'-'+i,k
 if row[11]:prev[key][j]=list(map(float,row[11:16]))
 if row[-1]=='位置要確認':pos[key].add(j)
def check(m,js):
 status={}
 for j,v in js.items():
  if j not in m:status[j]='未検出';continue
  x,y,c,_,d=m[j]
  other=min(math.dist((x,y),pt) for n,pt in js.items() if n!=j)
  status[j]='検出' if d<=10 else '対応保留' if other<d*.62 or c<145 else '位置要確認'
 return status
def audit(z,js):
 m=z['mark'];z['st']=check(m,js)
 z['far']={n for n,s in z['st'].items() if s=='位置要確認'}
 z['valid']={n for n,s in z['st'].items() if s in ('検出','位置要確認')}
 z['max']=max([m[n][-1] for n in z['valid']] or [0])
 z['light']=sum(q[2]<175 for q in m.values())
 z['lost']=len(js)-len(z['valid'])
 z['offset']=sum(m[n][-1] if n in z['valid'] else 35 for n in js)/len(js)
def choose(key,k,js,opts):
 p=key[:-3];b=opts[0];t=pos[key,k]
 assert t==b['far']
 hair=p=='back' and b['lockdiff']>1
 clip=p=='clip' and b['palette']>.4
 def gain(z):
  if z is b:return 0
  if z['edge']>.015 or z['wrong']>b['wrong']:return -1
  if z['far']-t or not t<=z['valid']:return -2
  if z['lost']>b['lost']+1 or z['miss']>b['miss']+1:return -3
  if z['iou']<b['iou']-.035 or z['face']<b['face']-.15:return -4
  if z['light']>b['light']+1 or z['palette']>.4>=b['palette'] or z['lockdiff']>max(1,b['lockdiff']):return -5
  if max([z['mark'][n][-1]-b['mark'][n][-1] for n in b['valid']&z['valid']]+[0])>2:return -6
  if z['offset']>b['offset']+3.5:return -7
  fixed=len(t-z['far'])+int(hair and z['lockdiff']<=1)+int(clip and z['palette']==0)
  if p=='clip' and k=='90' and key in ('clip-05','clip-09','clip-16','clip-17') and z['src'].startswith('batch'):
   from clipcheck import clip as findclip
   f,cell=z['src'].split('#')
   if not findclip(tile(cv.imread(f),int(cell)),D[key[-2:]+'-090'],z):
    fixed=1
  if not fixed and not (t and z['max']+1<b['max']):return -8
  return 100*fixed-25*(z['lost']-b['lost'])-15*(z['light']-b['light'])+4*(b['offset']-z['offset'])+10*(b['palette']-z['palette'])+4*(b['lockdiff']-z['lockdiff'])+20*(z['iou']-b['iou'])+7*(z['face']-b['face'])+b['max']-z['max']+z['contrast']*.01
 for v in opts:v['gain']=gain(v)
 # Visually reviewed choices for partially occluded outlines.
 manual={('back-09','90'):'R1',('back-09','135'):'batch7/out_back-0.png#2',('back-13','270'):'batch7/out_back-0.png#7',('bangs-06','90'):'R1',('bangs-13','90'):'batch9/out_bangs-0.png#7',('cardigan-03','45'):'batch5/out_cardigan-0.png#1'}
 if (key,k) in manual:
  pick=next(z for z in opts if z['src']==manual[key,k])
  assert not pick['far'] and t<=pick['valid']
  return pick
 return max(opts,key=lambda z:z['gain'])
def export():
 from mixed import mixed
 more=mixed()
 candidates=defaultdict(list)
 for a in range(1,7):
  s=Path('pass'+str(a));folder='test'+str(a)
  if not s.exists():continue
  run(s,folder);run_more(s,folder)
  for f in sorted(Path(folder).glob('*.json')):
   candidates[f.stem].append((a,json.loads(f.read_text())))
 rows=[];pts=[];remaining=defaultdict(dict);result={};log=[];review=[];summary=[]
 for row in views:
  p,i,k,src=row[:4];key=p+'-'+i;idx=int(k)//45;js=D[f'{i}-{int(k):03}']['j']
  b=dict(zip('rawmax rawfar miss weak iou face wrong color locks lockdiff palette'.split(),map(float,row[-11:])))
  b.update(mark=prev[key,k],src=src)
  opts=[b]
  if k in jobs.get(key,{}):
   for a,rr in candidates[key]:
    z=rr[idx];z.update(costs(p,i,idx,z));z['src']='R'+str(a);opts.append(z)
   for filename,z in more.get((key,idx),[]):
    z.update(costs(p,i,idx,z));z['src']=filename;opts.append(z)
  for z in opts:audit(z,js)
  z=choose(key,k,js,opts)
  for l in opts[1:]:log.append([p,i,k,l['src'],round(l['gain'],3),l['lost'],len(l['far']),l['lockdiff'],l['palette']])
  flags=[]
  if z['far']:flags.append('位置')
  if p=='back' and z['lockdiff']>1:flags.append('後ろ髪')
  if p=='clip' and z['palette']>.4:flags.append('髪留め')
  if flags:remaining[key][k]=[q for q in jobs[key][k] if q[0] in z['far']]
  fields='max lost light iou face color locks lockdiff palette'.split()
  rows.append([p,i,k,src,z['src'],'・'.join(flags)]+[l[f] for l in (b,z) for f in fields])
  result.setdefault(key,[]).append([src,z['src'],flags,*[[l[f] for f in fields] for l in (b,z)],js])
  for j,v in js.items():pts.append([p,i,k,j,*v,*[q for l in (b,z) for q in [*l['mark'].get(j,['']*5),l['st'][j]]]])
  summary.append([p,b,z])
 def out(f,head,body):
  with open(f+'.csv','w',encoding='utf-8-sig') as a:
   w=csv.writer(a,lineterminator='\n');w.writerow(head);w.writerows(body)
 hdr='部位 番号 角度 v3 v4 残件'.split()+[s+'_'+f for s in ('v3','v4') for f in fields]
 out('views',hdr,rows);out('review',hdr,[r for r in rows if r[5]])
 out('trials','部位 番号 角度 候補 評価 未確定 位置超過 毛束差 色差'.split(),log)
 h='部位 番号 角度 印 x y'.split()+[s+'_'+f for s in ('v3','v4') for f in 'x y contrast dark px 判定'.split()]
 out('checked',h,pts);out('target122',h,[r for r in pts if r[11]=='位置要確認'])
 Path('left.json').write_text(json.dumps(remaining))
 Path('views.js').write_text('const views='+json.dumps(result,ensure_ascii=False,separators=(',',':'))+';\n')
 assert len(rows)==1296 and len(pts)==14769 and sum(r[11]=='位置要確認' for r in pts)==122
 print(len(candidates),len(log),Counter(r[4].split('/')[0] for r in rows if r[3]!=r[4]),Counter(r[5] for r in rows if r[5]))
 print('reject',Counter(int(l[4]) for l in log if l[4]<0))
 sums=[]
 for g in ['total']+sorted(set(r[0] for r in rows)):
  for col in (1,2):
   a=[r[col] for r in summary if g=='total' or g==r[0]]
   errs=[z['mark'][n][-1] for z in a for n in z['valid']]
   sums.append([g,'v'+str(col+2),len(errs),sum(e>10 for e in errs),*np.round(np.percentile(errs,[50,95,100]),3),sum(z['light'] for z in a),sum(z['wrong'] for z in a),sum(z['lockdiff']>1 for z in a),sum(z['palette']>.4 for z in a),*[round(float(np.mean([z[v] for z in a])),6) for v in ['iou','color','face','palette']]])
 out('summary','部位 版 照合点 10px超 中央値 p95 最大 薄い印 顔候補 毛束候補 色候補 IoU 素体色差率 顔相関 部位色差'.split(),sums)
 print(sums[:2])
if __name__=='__main__':export()
