from mixed import *
keys=list(map(int,sys.argv[1:])) or [17,18,31,37]
chunks=[];ids=[];series=[];gains=[]
for mask in keys:
 assert 0<=mask<48
 q=json.load(open('cases18/%d.json'%mask))
 ids.append([]);series.append(q['loads']);gains.append([])
 for row in q['samples'][::4]:
  v,_=key(row)
  gains[-1].append(float(amplitude(np.reshape(row,(-1,7)))))
  ids[-1].append(len(chunks))
  chunks.append(v.tobytes())
enc=base64.b64encode(gzip.compress(struct.pack('<II',len(v),len(t))+t.astype('<u2').tobytes()+b''.join(chunks),compresslevel=4,mtime=0)).decode()
Path('transitions.js').write_text('const meshIndex='+json.dumps(ids)+';\nconst packed="'+enc+'";\nconst masks='+json.dumps(keys)+',loads='+json.dumps(series)+',amounts='+json.dumps(gains)+';\n')
