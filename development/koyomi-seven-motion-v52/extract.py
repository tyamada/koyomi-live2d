"""Run with a copy of the breathing v1 original exhale.png."""
import cv2 as cv
import numpy as np
from pathlib import Path
root=Path("art")
root.mkdir(exist_ok=True)
sheet=cv.imread("exhale.png")
assert sheet.shape[:2]==(1086,1448)
for j in range(8):
    x,y=362*(j%4),543*(j//4)
    body=sheet[y:y+543,x:x+362].copy()
    body[:99]=255
    cv.imwrite(str(root/f"stance{j}.png"),body)
front=sheet[:100,115:245].copy()
for name,l,r,t,b in [('right',37,59,40,73),('left',71,93,40,73),('mouth',58,72,81,88)]:
    a=front[t:b,l:r]
    mask=np.minimum(1,np.maximum(0,(205.-a[:,:,1])/24))
    mask=cv.dilate(mask.astype('float32'),np.ones((3,3),'uint8'))
    if name!='mouth':
        # Include the sclera surrounded by the upper and lower lid.
        cv.ellipse(mask,(11,21),(6,7),0,0,360,1.,-1)
        mask[30:,:]=0
        mask[24:,0:3]=0
        mask[24:,-3:]=0
    cv.imwrite(str(root/(name+'.png')),np.dstack((a,(mask*255).astype('uint8'))))
