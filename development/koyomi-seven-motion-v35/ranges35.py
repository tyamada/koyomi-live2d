import json
from pathlib import Path
ranges={}
for file in Path('raw').glob('*.json'):
 m,d,arms,g,a=json.load(open(file))
 for t in range(len(a)):
  f=t-max(-d,0)
  e=[x for x in arms if x[0]<f]
  if e and f-e[-1][0]>=153:continue
  k=json.dumps([m,d,e,[x for x in g or [] if x[0]<f]],separators=(',',':'))
  ranges[k]=max(ranges.get(k,0),t)
json.dump(ranges,open('ranges35.json','w'),separators=(',',':'),sort_keys=True)
