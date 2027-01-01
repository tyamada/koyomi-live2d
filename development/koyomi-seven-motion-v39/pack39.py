from surface39 import *
keys=list(map(int,sys.argv[1:])) or [24, 25, 27, 36, 38, 47]
chunks=[];ids=[];series=[];gains=[]
for mask in keys:
 assert 0<=mask<72
 q=json.load(open('final/%d.json'%(128+mask)))
 ids.append([]);series.append(q['loads']);gains.append([])
 for row in q['samples'][::4]:
  v,_=key(row)
  gains[-1].append(float(amplitude(np.reshape(row,(-1,7)))))
  ids[-1].append(len(chunks))
  chunks.append(v.tobytes())
enc=base64.b64encode(gzip.compress(struct.pack('<II',len(v),len(t))+t.astype('<u2').tobytes()+b''.join(chunks),compresslevel=4,mtime=0)).decode()
Path('switch.js').write_text('const meshIndex='+json.dumps(ids)+';\nconst packed="'+enc+'";\nconst masks='+json.dumps(keys)+',loads='+json.dumps(series)+',amounts='+json.dumps(gains)+';\n')
