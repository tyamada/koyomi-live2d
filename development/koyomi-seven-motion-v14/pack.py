import struct,gzip,base64,json
from pathlib import Path
import numpy as np
info=json.loads(Path('volumes.json').read_text())
chunks=[];lookup={};tracks=[]
with open('body.bin','rb') as src:
 for name,d in info.items():
  track=[]
  for frame in d['samples'][::4]:
   h=src.read(8);n,m=struct.unpack('<II',h)
   b=h+src.read(24*n+6*m)
   assert len(b)==8+24*n+6*m
   if b not in lookup:
    lookup[b]=len(chunks);chunks.append(b)
   track.append(lookup[b])
  tracks.append(track)
 assert not src.read()
raw=b''.join(chunks)
enc=base64.b64encode(gzip.compress(raw,compresslevel=3,mtime=0)).decode()
Path('frames.js').write_text('const meshIndex='+json.dumps(tracks,separators=(',',':'))+';\nconst packed="'+enc+'";\n')
print(len(chunks),len(raw),len(enc))
