"""Use normal and utility priority concurrently for project-owned jobs."""
import sys
def command(args,group,slot):
 if sys.platform!='darwin':raise RuntimeError('macOS required for taskpolicy')
 size={'mesh':6,'motion':4}[group]
 if not args or not 0<=slot<size:raise ValueError('invalid worker')
 if slot<(4 if group=="mesh" else 1):return args
 return ['/usr/sbin/taskpolicy','-c','utility',*args]
