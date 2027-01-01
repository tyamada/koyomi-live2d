from concurrent.futures import ProcessPoolExecutor
import sys,subprocess,os
from pathlib import Path
import verify42 as v
def group(i):
 with open(f'run{i}','w') as f:subprocess.run(['node','stress47.cjs','final47',str(i)],stdout=f,check=True)
def task(i):
 v.audit(i)
if __name__=='__main__':
 Path('checked').mkdir(exist_ok=True)
 with ProcessPoolExecutor(4) as e:list(e.map(group,range(4)))
 with ProcessPoolExecutor(6) as e:list(e.map(task,range(176)))
