from details import *
import shutil
for s,f in [(V,'old'),(P/'koyomi-component-art-v3'/'raw','new'),(P/'koyomi-component-art-v3'/'extra','third')]:
 for p in s.glob('*/*-00.png'):
  a=Path('ref')/f/p.parent.name
  a.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(p,a/p.name)
 run(Path('ref')/f,f)
 run_more(Path('ref')/f,f)
