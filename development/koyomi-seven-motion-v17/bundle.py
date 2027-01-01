from mixed import *
keys=list(map(int,sys.argv[1:])) or [121,122,124,120]
chunks=[];ids=[];series=[];gains=[]
for mask in keys:
 assert 1<=mask<128 and (mask&7) in (0,1,2,4)
 q=json.load(open('cache/%d.json'%mask))
 ids.append([]);series.append(q['loads']);gains.append([])
 for row in q['samples'][::4]:
  v,_=key(row)
  gains[-1].append(float(amplitude(np.reshape(row,(-1,7)))))
  ids[-1].append(len(chunks))
  chunks.append(struct.pack('<II',len(v),len(t))+v.tobytes()+t.astype('<u2').tobytes())
enc=base64.b64encode(gzip.compress(b''.join(chunks),compresslevel=4,mtime=0)).decode()
Path('mixed-data.js').write_text('const meshIndex='+json.dumps(ids)+';\nconst packed="'+enc+'";\nconst masks='+json.dumps(keys)+',loads='+json.dumps(series)+',amounts='+json.dumps(gains)+';\n')
