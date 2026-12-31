from fit import *
def criteria(k,z):
 if z['missing'] or '位置要確認' in z['st'].values():return '印'+z['missing']
 if z['lockdiff']>max(1,old(k)['lockdiff']):return '毛'
 if z['wrong']>int(k==('back','02','135')):return '顔'
 if k[0]=='clip' and z['palette']>0:return '留'
 if z['light']>old(k)['light']:return '薄'
 if z['iou']<float(vs[k][9]):return '輪'
 return 'OK'
def limit(k):return min(skirts.get(k,1),old(k)['palette'])
def fits(k):
 out=[]
 for f in sorted(Path('placed').glob('-'.join(k)+'-*.json')):
  z=json.loads(f.read_text());z['path']=str(f.with_suffix('.png'));out.append(z)
 return out
if __name__=='__main__':
 for k in targets:
  zz=fits(k);print(*k,' '.join('%s%+.4f/%s'%(criteria(k,z),z['iou']-float(vs[k][9]),z['palette']) for z in zz[:4]))
