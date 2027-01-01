"""Keep six geometry jobs and three pose jobs at normal priority."""
def command(args,group,slot):
 size={'mesh':6,'motion':4}[group]
 if not args or not 0<=slot<size:raise ValueError('invalid worker')
 if group=='motion' and slot==1:
  return ['/usr/sbin/taskpolicy','-b',*args]
 return args
