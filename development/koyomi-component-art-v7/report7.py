from verify7 import *
def write(path,h,a):
 with open(path+'.csv','w',encoding='utf-8-sig') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(h);w.writerows(a)
cols='max lost light iou face color locks lockdiff palette'.split()
data={};vv=[];jj=[];ss=[];recovered=[];cc=[];previous=[]
for key,r in vs.items():
 p,i,a=key;b=old(key);z=picks.get(key,b);name=p+'-'+i
 vals=[[v[c] for c in cols] for v in [b,z]]
 tags=(['顔・素体色・関節印・袖口'] if key in picks else [])+(['識別色確認'] if key in skirts else [])
 vv.append([*key,b['src'],z['src'],'・'.join(tags),*vals[0],*vals[1]])
 data.setdefault(name,[]).append([b['src'],z['src'],tags,*vals,D[i+'-'+a.zfill(3)]['j']])
 if key in skirts:
  assert z['palette']<=b['palette']
  cc.append([*key,skirts[key],b['palette'],z['palette'],round(z['palette']-b['palette'],4)])
 for j,t in js[key].items():
  u=t[:6]+t[12:18]+z['mark'].get(j,['']*5)+[z['st'][j]]
  jj.append(u)
  if (*key,j) in prior:previous.append(u)
  if (*key,j) in recover:recovered.append(u)
  if t[-1]=='検出' :assert u[-1]=='検出' and float(u[-2])<=10
assert len(jj)==14769 and len(previous)==122 and len(recovered)==27 and len(cc)==11 and all(v[-1]!='位置要確認' for v in jj)
Path('views.js').write_text('const views='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')
write('outline','部位 番号 角度 輪郭v5 輪郭v6 輪郭v7 顔v5 顔v6 顔v7 色差率v5 色差率v6 色差率v7 再作画 採用'.split(),outlines)
write('views','部位 番号 角度 v6 v7 修正'.split()+[s+'_'+c for s in ['v6','v7'] for c in cols],vv)
hdr='部位 番号 角度 印 x y'.split()+[s+'_'+c for s in ['v6','v7'] for c in 'x y contrast dark px 判定'.split()]
for f,a in [('checked',jj),('target27',recovered),('previous122',previous)]:write(f,hdr,a)
write('skirt','部位 番号 角度 v3 v6 v7 v7−v6'.split(),cc)
for p in ['total']+sorted(set(k[0] for k in vs)):
 for n in [0,1]:
  a=[v for v in vv if p=='total' or v[0]==p]
  vals=[float(t[10+6*n]) for t in jj if t[11+6*n]=='検出' and (p=='total' or p==t[0])]
  ss.append([p,'v'+str(6+n),len(vals),sum(v>10 for v in vals),*np.round(np.percentile(vals,[50,95,100]),3),int(sum(v[8+n*9] for v in a)),*[round(float(np.mean([v[idx+n*9] for v in a])),6) for idx in [9,10,11,14]]])
write('summary','部位 版 検出 10px超 中央値 p95 最大 薄い印 IoU 顔相関 素体色差率 部位色差'.split(),ss)
print(Counter(r[-1] for r in jj),max(float(v[-2]) for v in recovered),max(float(v[-2]) for v in previous),sum(r[5]>float(r[3]) for r in cc),np.mean([r[4] for r in cc]),np.mean([r[5] for r in cc]))
