import cv2 as c,numpy as np
def convert(im,gain,Y,j):
 # RGB to limited-range BT.601, with navy-aware chroma sampling
 Y=Y.copy()
 a=im[596:726].astype(np.float32)
 b,g,r=c.split(a)
 w=np.clip((b-r-4)/16,0,1)*np.clip((135-g)/55,0,1)
 cb=(b*.439216-g*.290993-r*.148223)
 cr=(r*.439216-g*.367788-b*.071428)
 # Area filtering
 def half(q):return c.resize(q,None,fx=.5,fy=.5,interpolation=c.INTER_AREA)
 # Taper at both ends of the strip. Limit to the vicinity of skin.
 skin=(np.clip((r-b-15)/30,0,1)*np.clip((g-80)/70,0,1))
 near=c.dilate(half(skin),np.ones((9,9),np.uint8))
 mask=c.GaussianBlur(near,(7,7),1.1)*np.minimum(1,np.minimum(np.arange(65),np.arange(64,-1,-1))/5)[:,None]
 # During recovery, preserve isolated fabric between the fingers.
 strength=np.clip((j-96)/9,0,1)
 if strength:
  # Prevent crown chroma from bleeding into bright background cells.
  hair=im[200:320,960:].min(2)
  pale=half((hair>233).astype(np.float32))
  limit=Y[1080:].reshape(2,540,960)[:,100:160,480:]
  limit[:]=np.rint(limit+(np.array([126.,130.])[:,None,None]-limit)*strength*np.clip(pale*2,0,1)*1.0)
  t=3.0
  blue=half(w)
  edge=np.clip(blue*4,0,1)*np.clip((.9-blue)*2.5,0,1)
  edge[:,:480]=0
  edge*=np.clip((blue-.25)*5,0,1)
  fraction=.4
  gain=gain*(1-strength*fraction*(np.arange(960)[None,:]>=480)*np.clip((.38-blue)*7,0,1))
 for i,v in enumerate([cb,cr]):
  chroma=(half(v)+half(v*w)*gain)/(1+half(w)*gain)
  if strength:chroma+=(1 if i==0 else -1)*edge*strength*t
  dst=Y[1080:].reshape(2,540,960)[i,298:363]
  dst[:]=np.rint(dst+(128+chroma-dst)*mask)
 return Y
