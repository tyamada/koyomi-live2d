import sys
import verify42 as vv, json,numpy as np,cv2,ctypes as ct,glob,sys,subprocess as sp
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from itertools import groupby
cv2.setNumThreads(1)
draw=ct.CDLL('./draw.dylib').draw
draw.argtypes=[ct.c_void_p,ct.c_int,ct.c_int]+[ct.c_void_p]*3+[ct.c_int,ct.c_void_p]
col=np.array([0xffcba2,0xe8906c,0xf1ab83,0xe7a07b,0xe7a07b,0x575598,0xef805e,0xed694b,0x24b8bb,0x129ea9,0xff946e,0xfa755b,0x36c8c7,0x23afb4]+[0xffac77]*6+[0x75e1d6]*6,'i')
def render(p,x,y,s,a,w,h):
 a=np.deg2rad(a);c=np.cos(a);b=np.sin(a)
 z=p@np.array([[c,0,b],[0,1.,0],[-b,0,c]])
 z=(z-[x,y,0])*s*2+[w,h,0]
 img=np.full((2*h,2*w,3),255,'uint8')
 draw(img.ctypes.data,w*2,h*2,z.ctypes.data,vv.t.ctypes.data,vv.part.ctypes.data,len(vv.t),col.ctypes.data)
 return cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA)
