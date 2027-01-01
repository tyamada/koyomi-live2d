from policy42 import command
import subprocess as sp,sys,time,json,os,tempfile
from pathlib import Path
mode=sys.argv[1]
if "player" in sys.argv:os.environ["COUNT_EVERY_INTERVAL"]="1"
kids=[]
with tempfile.TemporaryDirectory() as tmp:
 def count(i):
  s=(Path(tmp)/str(i)).read_text().splitlines()
  return int(s[-1]) if s else 0
 def counters():
  assert all(k.poll() is None for k in kids)
  return list(map(count,range(len(kids))))
 try:
  for i in range(10):
   args=[sys.executable,'loadMesh43.py',str(i)] if i<6 else ['node','loadArm43.cjs',str(i-6)]
   if mode=='balanced' and i not in (0,1,6,7):args=['/usr/sbin/taskpolicy','-c','utility',*args]
   elif mode=='mixed' and i in (3,4,5,8,9):args=['/usr/sbin/taskpolicy','-c','utility',*args]
   elif mode=='cadence':args=command(args,'mesh' if i<6 else 'motion',i if i<6 else i-6)
   elif mode=='utility':args=['/usr/sbin/taskpolicy','-c','utility',*args]
   elif mode=='nice':args=['/usr/bin/nice','-n','5',*args]
   elif mode not in ('normal','balanced','mixed'):raise ValueError(mode)
   with open(Path(tmp)/str(i),'w') as f:kids.append(sp.Popen(args,stdout=f))
  t=time.monotonic()
  while min(counters())==0:
   assert time.monotonic()-t<90
   time.sleep(.1)
  for r in sys.argv[2:]:
   with sp.Popen(['node','playtest43.cjs'] if r=='player' else ['node','native43.cjs',r],stdout=sp.PIPE,text=True) as p:
    for line in p.stdout:
     if line.strip()=='BEGIN':start=counters()
     if line.strip()=='END':end=counters()
   assert p.returncode==0
   work=[b-a for a,b in zip(start,end)]
   if r=='player':
    Path('work43-player.json').write_text(json.dumps(dict(mode=mode,meshIntervals=work[:6],poseUpdates=work[6:]),indent=2)+'\n')
    assert min(work)>0
    print(work,Path('port43.json').read_text())
    continue
   q=json.loads(Path(f'latency43-{r}.json').read_text())
   print(r,mode,work,q['startDelay'],q['readyFromSchedule'],flush=True)
   Path(f'work43-{r}.json').write_text(json.dumps(dict(mode=mode,meshIntervals=work[:6],poseUpdates=work[6:]),indent=2)+'\n')
   assert min(work)>0
 finally:
  for k in kids:
   if k.poll() is None:k.terminate()
  for k in kids:k.wait()
