import mixed
import ctypes as ct
fast=ct.CDLL('./sweep42.dylib').scan
fast.argtypes=mixed.scan.argtypes
mixed.scan=fast
from verify39 import *
