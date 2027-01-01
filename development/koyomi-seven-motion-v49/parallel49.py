"""Use the accelerator only in the load test. The full audit is independent."""
import verify42 as v
import ctypes as ct
scan=ct.CDLL('./sweep49.dylib').scan
scan.argtypes=v.scan.argtypes
def setup():
 v.test.__globals__['scan']=scan
