"""Use identical scheduling for all four pose workers and six surface workers."""
def command(args,group,slot):
 size={'mesh':6,'motion':4}[group]
 if not args or not 0<=slot<size:raise ValueError('invalid worker')
 return args
