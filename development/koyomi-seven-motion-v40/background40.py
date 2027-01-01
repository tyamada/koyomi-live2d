"""Launch only the requested work as a background task on macOS."""
import os,sys
from pathlib import Path
def command(args):
 if sys.platform!='darwin':raise RuntimeError('macOS required for taskpolicy')
 if not args:raise ValueError('command required')
 return ['/usr/sbin/taskpolicy','-b',*args]
if __name__=='__main__':
 cmd=command(sys.argv[1:])
 os.execv(cmd[0],cmd)
