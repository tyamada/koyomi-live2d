from select_views import *
data=json.loads(Path('records.json').read_text())
def report():
 values=defaultdict(list);out={};rows=[];jrows=[];bad=[];stat=[]
 for key,a in data.items():
  p,i=key.split('-');out[key]=[]
  for k,(b,z) in enumerate(a):
   ref=D[f'{i}-{k*45:03}'];js=ref['j']
   for v in (b,z):
    v['max']=round(max([m[-1] for m in v['mark'].values()] or [0]),3)
    v['far']=sum(m[-1]>10 for m in v['mark'].values())
   for j,xy in js.items():
    r=[p,i,k*45,j,*xy]
    for v in (b,z):r+=v['mark'].get(j,['']*5)
    jrows.append(r)
   labels=[]
   if z['far']:labels.append('位置')
   if z['miss']:labels.append('未検出')
   if z['weak']:labels.append('濃さ')
   if z['iou']<.8:labels.append('輪郭')
   if z['wrong']:labels.append('顔')
   if z['lockdiff']>1:labels.append('毛束')
   if z['palette']>.4:labels.append('色')
   fields='max far miss weak iou face wrong color locks lockdiff palette'.split()
   row=[p,i,k*45,z['source'],'・'.join(labels)]+[v[f] for v in (b,z) for f in fields]
   rows.append(row)
   if labels:bad.append(row)
   out[key].append([z['source'],labels,*[[v[f] for f in fields] for v in (b,z)],js])
   values[p].append((b,z));values['total'].append((b,z))
 for p,a in values.items():
  for ind in [0,1]:
   group=[t[ind] for t in a];m=np.array([v for t in group for v in t['mark'].values()])
   line=[p,['v2','v3'][ind],len(a),sum(v['source']!='v2' for v in group),len(m),sum(t['miss'] for t in group),*np.round(np.percentile(m[:,-1],[50,95,100]),3),int(sum(m[:,-1]>10)),int(sum(m[:,2]<175)),round(float(np.mean(m[:,2])),3),round(float(np.std(m[:,2])),3),sum(t['wrong'] for t in group),sum(t['lockdiff']>1 for t in group),sum(t['palette']>.4 for t in group),*[round(float(np.mean([t[f] for t in group])),5) for f in ['iou','face','color','palette']]]
   stat.append(line)
   if p=='total':print(line)
 def write(fn,header,tab):
  with open(fn+'.csv','w',encoding='utf-8-sig') as f:
   w=csv.writer(f,lineterminator='\n');w.writerow(header);w.writerows(tab)
 header='部位 No 角度 採用 要確認'.split()+[v+'_'+q for v in ['v2','v3'] for q in fields]
 write('views',header,rows);write('review',header,bad)
 write('joints','部位 No 角度 基準点 素体x 素体y'.split()+[v+'_'+q for v in ['v2','v3'] for q in 'x y contrast dark err_px'.split()],jrows)
 write('summary','部位 版 図数 差替 検出 未検出 中央px p95px 最大px 10px超 弱い印 平均濃淡差 標準偏差 顔候補 毛束候補 色候補 輪郭IoU 顔相関 素体色差率 部位色差'.split(),stat)
 Path('views.js').write_text('const views='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n')
 print('flagged',len(bad),'joint observations',len(jrows))
if __name__=='__main__':report()
