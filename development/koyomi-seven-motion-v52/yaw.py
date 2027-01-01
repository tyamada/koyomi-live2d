"""One contour per frame. Artwork units at 362 x 543. +X screen right."""
import cv2 as cv
import numpy as np
from math import sin,cos,pi,radians
from functools import lru_cache
cv.setNumThreads(1)
S=4
INK=(49,48,72)
SKIN=(196,220,255)
def ease(t):
    t=min(1,max(0,t))
    return t**3*(10-15*t+6*t*t)
def angle(f):
    return 45*(-ease(f/84)+2*ease((f-112)/120)-ease((f-260)/84))
def cubic(v):
    # Catmull-Rom through contour samples
    a=np.array([v[0],*v,v[-1]],float)
    t=np.arange(12)[None,:,None]/12
    p,q,r,s=[a[i:i+len(v)-1,None] for i in range(4)]
    out=q+.5*t*(r-p+t*(2*p-5*q+4*r-s+t*(3*(q-r)+s-p)))
    return np.vstack((out.reshape(-1,2),a[-1]))
def pts(points):
    return np.rint(np.array(points)*S).astype('int32')
def line(a,path,color=INK,width=.9):
    cv.polylines(a,[pts(cubic(path))],False,color,round(S*width),cv.LINE_AA)
def ellipse(a,x,y,w,h,color,tilt=0):
    cv.ellipse(a,(round(x*S),round(y*S)),(round(w*S),round(h*S)),tilt,0,360,color,-1,cv.LINE_AA)
def feature(a,src,x,y,w):
    if w<.35:return
    l,t=round((x-w/2)*S),round((y-src.shape[0]/2)*S)
    b=cv.resize(src,(max(1,round(w*S)),src.shape[0]*S),interpolation=cv.INTER_CUBIC)
    m=b[:,:,3:4].astype('f')/255
    roi=a[t:t+b.shape[0],l:l+b.shape[1]]
    roi[:]=roi*(1-m)+b[:,:,:3]*m
eyes=[cv.imread('art/'+name+'.png',-1) for name in ('right','left')]
lips=cv.imread('art/mouth.png',-1)
# Front and profile outline landmarks measured on the original sheets.
front=[(0,10),(-13,12.5),(-25,21),(-32,34),(-33,47),(-31,59),(-28,69),(-26,74),(-25,77),(-23,81),(-21,84),(-18,87),(-13,91),(-6,95),(0,97),(6,95),(13,91),(20,86),(26,75),(31,59),(33,46),(31,32),(23,19),(12,12)]
side=[(0,10),(-14,12),(-26,20),(-33,32),(-35,45),(-33.5,59),(-34,66),(-39,72),(-38,76),(-36,80),(-34,84),(-33,88),(-31,94),(-29,96.5),(-24,97),(-16,95),(-6,90),(7,82),(21,76),(34,64),(40,46),(36,29),(24,16),(12,11)]
back=[(0,10),(-13,12),(-25,20),(-32,32),(-34,46),(-33,55),(-30,64),(-28,70),(-25,74),(-22,77),(-19,79),(-15,81),(-10,82),(-5,82),(0,82),(5,82),(12,82),(20,79),(28,70),(32,59),(34,46),(31,32),(24,19),(13,12)]
def ear(a,x,d,w,shade):
    def curve(path):return [(x+d*dx*w,y) for dx,y in path]
    outline=curve([(-4,66),(-1,62),(4,61),(6,66),(4,74),(0,79),(-3,79)])
    cv.fillPoly(a,[pts(cubic(outline))],SKIN,cv.LINE_AA)
    if shade<.8:
        # Draw the ear rim from the rear as the far edge becomes hidden
        curve2=curve([(-3,79),(-5,76),(-5,70),(-4,66)])
        cv.fillPoly(a,[pts(cubic(outline+curve2))],SKIN,cv.LINE_AA)
        if shade<.5:line(a,curve2,INK,.85)
    line(a,outline,INK,.85)
    if shade>.25:
        line(a,curve([(-3,68),(0,65),(3,66),(3,70),(1,74),(-2,76)]),(123,142,202),.95)
        line(a,curve([(0,66),(-1,69),(1,72),(-2,75)]),(142,164,221),1)
@lru_cache(None)
def neck(j):
    a=np.full((99*S,130*S,3),255,'uint8')
    x=[65,64,63,63.5,65,58.5,55,54.5][j]
    path=[(x-12,99),(x-12.5,91),(x-13,67),(x+13,67),(x+12.5,91),(x+12,99)]
    cv.fillPoly(a,[pts(path)],SKIN)
    cv.fillPoly(a,[pts([(x-12,73),(x+12,73),(x+12,87),(x,94),(x-12,88)])],(154,179,235))
    line(a,path[:3]);line(a,path[3:])
    return a,x
def head(j,yaw):
    base,axis=neck(j)
    a=base.copy()
    camera=j*pi/4
    t=radians(yaw)-camera
    cx=axis+3.68*(sin(t)+sin(camera))
    d=1 if sin(t)<=0 else -1
    u=abs(sin(t));v=cos(t)
    contour=np.array(front if v>=0 else back,dtype=float)
    contour+=(np.array(side)-contour)*(u**1.7 if v>=0 else u**2.7)
    if v<0:
        contour[6:12,0]+=np.array([0,4,3,2,1,0])*ease(-v/.45)
    else:
        contour[7,0]+=3*sin(2*abs(t))**2
        contour[8,0]+=1.3*sin(2*abs(t))**2
    contour[:,0]=cx+d*contour[:,0]
    path=cubic([contour[-1],*contour,contour[0],contour[1]])[12:-12]
    # Draw only the far ear below the skull.
    ear(a,cx-d*30*v,-d,1,v+1)
    mask=np.zeros(a.shape[:2],'uint8')
    cv.fillPoly(mask,[pts(path)],255,cv.LINE_AA)
    a[mask>100]=SKIN
    ellipse(a,cx-16,19,6.6,2,(219,235,255),-34)
    # Far-side details taper into the silhouette. Pitch and roll are zero.
    surface=a.copy()
    for idx,k in enumerate((-1,1)):
        near=k*d>0
        if near:
            show=ease((v+.37)/.35)
            w=(.53+.47*max(v,0)+.19*u)*show
            x=k*15.6*v-(25+14*(1-show))*u*d
        else:
            show=ease((v-.32)/.39)
            w=max(0,v-.24*u)*show
            x=k*15.6*v-(27+6*(1-show))*u*d
        feature(surface,eyes[idx],cx+x,56.5,22*w)
    if v>.001:
        feature(surface,lips,cx-30*d*u,84.5,14*(.51+.49*v)*ease(v/.23))
        if v>.26:
            line(surface,[(cx-32*d*u,75),(cx-32*d*u,76.4)],(117,141,195),.8)
    inside=cv.erode(mask,np.ones((6,6),'uint8'))>160
    a[inside]=surface[inside]
    cv.polylines(a,[pts(path)],True,INK,3,cv.LINE_AA)
    # The near ear is drawn once. Reveal it progressively over the cheek.
    ear_layer=np.full_like(a,255)
    ear(ear_layer,cx+d*(30*v+5*u),d,.96+.16*u,v+1)
    reveal=ease(u/.4)
    if u<.4:
        rim=cv.distanceTransform((mask>100).astype('uint8'),cv.DIST_L2,3)
        show=(rim<=reveal*18*S)
    else:
        show=True
    np.copyto(a,ear_layer,where=((ear_layer[:,:,0]<249)&show)[:,:,None])
    return a
