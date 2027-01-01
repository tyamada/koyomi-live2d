"""Run the motion and surface checks in the v39 calculation workspace."""
from background41 import command
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess as sp,sys
def run(group,slot,args):
 return sp.check_output(command(args,group,slot),text=True)
def motion(slot):
 a=run('motion',slot,['node','stress41.cjs','final',str(slot)])
 b=run('motion',slot,['node','continuity41.cjs',str(slot)])
 return a,b
def mesh(slot):
 # Each of the three normal workers takes two slices of nine.
 ids=[str(i) for i in range(176) if (0,1,2,3,4,5,0,1,2)[i%9]==slot]
 return run('mesh',slot,[sys.executable,'verify39.py',*ids])
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Assertions required')
 lock=Path('.v41-validation')
 lock.mkdir()
 try:
  Path('final').mkdir(exist_ok=True)
  Path('checked').mkdir(exist_ok=True)
  with ThreadPoolExecutor(4) as pool:
   columns=list(zip(*pool.map(motion,range(4))))
  for f,rows in zip(('all41','cont41'),columns):
   Path(f).write_text(''.join(rows))
  sp.run([sys.executable,'regression41.py'],check=True)
  if '--motion-only' not in sys.argv:
   with ThreadPoolExecutor(6) as pool:
    list(pool.map(mesh,range(6)))
   sp.run([sys.executable,'regression41.py','mesh'],check=True)
 finally:
  lock.rmdir()
