import sys,os
slot=int(sys.argv.pop())
from verify42 import *
from parallel49 import setup
setup()
i=96+slot
rows=json.loads(Path(f'final49/{i}.json').read_bytes())['samples'][::4]
k=0
a=key(rows[0])
while True:
 b=key(rows[k%(len(rows)-1)+1])
 bad,collision,seams=scanpair((a,b))
 assert not bad and not collision and not seams
 k+=1
 if k%16==0 or os.environ.get("COUNT_EVERY_INTERVAL"):print(k,flush=True)
 a=b if k%(len(rows)-1) else key(rows[0])
