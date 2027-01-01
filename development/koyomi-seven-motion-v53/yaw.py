"""Directional head study in artwork pixels. No imported model or skeleton."""
import cv2 as cv, numpy as np, json
from math import sin, cos, pi, radians
from functools import lru_cache
cv.setNumThreads(1)
K=4
ink=(52,52,78)
skin=(196,220,255)
warm=(151,175,234)
earline=(99,117,168)
necks=json.load(open('art/neck.json'))
def smooth(x):
    x=max(0,min(x,1))
    return x*x*x*(10+x*(6*x-15))
def angle(f):
    return -45*smooth(f/84)+90*smooth((f-112)/120)-45*smooth((f-260)/84)
def path(points,closed=False):
    a=np.array(points,dtype='f')
    b=np.vstack((a[-1],a,a[:2])) if closed else np.vstack((a[0],a,a[-1]))
    p,q,r,s=b[:-3],b[1:-2],b[2:-1],b[3:]
    t=np.arange(9,dtype='f')[:,None,None]/9
    y=q+t*.5*((r-p)+t*(2*p-5*q+4*r-s+t*(3*(q-r)-p+s)))
    return np.rint(K*np.vstack((y.transpose(1,0,2).reshape(-1,2),r[-1]))).astype('int32')
def fill(a,pts,c,stroke=None):
    contour=path(pts,True)
    cv.fillPoly(a,[contour],c,cv.LINE_AA)
    if stroke is not None:cv.polylines(a,[contour],True,stroke,3,cv.LINE_AA)
def line(a,pts,c=ink,w=3):
    cv.polylines(a,[path(pts)],False,c,w,cv.LINE_AA)
def oval(a,x,y,w,h,c,rot=0):
    cv.ellipse(a,(round(x*K),round(y*K)),(max(1,round(w*K)),max(1,round(h*K))),rot,0,360,c,-1,cv.LINE_AA)
def mix(x,xs,ys):
    return float(np.interp(x,xs,ys))
# Ordered landmarks on the frontal, oblique, lateral, rear oblique and rear art.
rings=np.array([
[(0,10),(-17,14),(-30,28),(-33,45),(-31,59),(-27,71),(-25,77),(-21,84),(-13,91),(0,97),(13,91),(21,84),(25,77),(27,71),(31,59),(33,45),(30,28),(17,14)],
[(0,10),(-17,14),(-32,26),(-37,42),(-36,58),(-34,68),(-33,73),(-32,82),(-28,89),(-20,97),(-9,94),(3,87),(12,79),(22,73),(32,59),(35,43),(30,27),(18,14)],
[(0,10),(-15,12),(-30,22),(-36,38),(-34,60),(-36,67),(-40,71),(-37,79),(-34,85),(-30,96),(-19,95),(-7,90),(6,82),(20,77),(35,64),(40,46),(34,28),(20,15)],
[(0,10),(-17,14),(-31,27),(-35,43),(-33,58),(-32,65),(-32,72),(-30,80),(-26,87),(-19,95),(-10,93),(2,88),(12,84),(21,77),(31,62),(36,45),(31,28),(17,14)],
[(0,10),(-17,14),(-30,28),(-34,45),(-32,59),(-29,69),(-26,76),(-20,83),(-14,88),(0,90),(14,88),(20,83),(26,76),(29,69),(32,59),(34,45),(30,28),(17,14)]
],dtype=float)
def outline(deg):
    i=min(3,int(deg/45));u=deg/45-i
    a,b=rings[i:i+2]
    m=(b-rings[max(0,i-1)])/2 if i else 0
    n=(rings[min(4,i+2)]-a)/2 if i<3 else 0
    return a+(b-a)*u*u*(3-2*u)+u*(1-u)*(m*(1-u)-n*u)
def eye(a,x,d,span,side,visible):
    if visible<.03:return
    # The upper lid stays wider than the iris in profile.
    w=span*visible
    def points(seq):
        return [(x+d*i*w,y) for i,y in seq]
    brow=points([(-.46,45),(-.16,44.6),(.21,45),(.49,47)])
    line(a,brow,(60,67,94),3)
    fill(a,points([(-.48,62),(-.35,57),(-.07,55.8),(.27,57),(.47,62),(.19,67),(-.18,68.5),(-.41,66)]),(241,247,255))
    radius=(4.75-2.68*side)*visible
    iris=x-d*w*(.08+.17*side)
    oval(a,iris,62.3,radius,7,(22,24,47))
    oval(a,iris,63.1,radius*.82,5.65,(49,83,164))
    oval(a,iris,60.5,radius*.79,4.2,(31,37,81))
    oval(a,iris,62,radius*.48,4,(17,16,32))
    oval(a,iris-radius*.52,59,radius*.34,1.55,(250,253,255))
    oval(a,iris+radius*.37,66,radius*.19,.7,(149,188,255))
    line(a,points([(-.41,55),(-.21,53),(.14,53.6)]),(111,134,188),2)
    line(a,points([(-.48,59),(-.32,56),(-.04,55.5),(.25,56.5),(.49,61)]),(26,22,36),6)
    line(a,points([(.26,57),(.48,60),(.4,64)]),(22,24,39),3)
def auricle(a,x,sign,deg):
    # Ear turns edge-on around the rear three-quarter view.
    r=mix(deg,[0,45,90,112,135,155,180],[.82,.95,1,.91,.65,.79,.9])
    def points(seq):return [(x+sign*u*r,y) for u,y in seq]
    rear=smooth((deg-95)/45)
    seq=[(-5,66),(-1,61),(3,61),(5.6,65),(5.1,70),(2.8,75),(-1,79),(-5,79)]
    edge=[(-3,61),(-1,60),(3,62),(5.5,67),(4,73),(1,78),(-2,79),(-3,76)]
    turn=smooth((deg-137)/43)
    # Mirror at the rear pole by following corresponding rim locations.
    rev=[(-1,61),(5,66),(5,79),(1,79),(-2.8,75),(-5.1,70),(-5.6,65),(-3,61)]
    rear_rim=np.array(edge)*(1-turn)+np.array(rev)*turn
    rim=points(np.array(seq)*(1-rear)+rear_rim*rear)
    fill(a,rim,skin)
    if turn>.4:
        line(a,[rim[-1],rim[0]],earline,3)
    line(a,rim,earline if 15<deg<170 else ink,3)
    if rear>0 and turn<.7:
        tail=[rim[-1],(x-sign*2*r,70),(x-sign*3*r,63),rim[0]]
        tone=rear*(1-smooth(turn/.7))
        line(a,tail,tuple(int(b*(1-tone)+e*tone) for b,e in zip(skin,earline)),3)
    col=tuple(int(z) for z in np.array([108,135,196])*(1-.62*rear)+np.array(skin)*.62*rear)
    if turn>.5:return
    line(a,points([(-3,69),(-1,65),(2,65),(3,68)]),col,3)
    line(a,points([(0,65),(-1,68),(1,72),(-2,75)]),col,4)
def head(j,yaw):
    phi=(45*j-yaw+180)%360-180
    deg=abs(phi);d=1 if phi>=0 else -1
    l,r=necks[j]
    axis=(l+r)/2
    cx=axis+3.68*(sin(j*pi/4)-sin(radians(phi)))
    a=np.full((99*K,130*K,3),255,'uint8')
    cv.rectangle(a,(l*K,65*K),(r*K,99*K),skin,-1)
    fill(a,[(l,78),(r,78),(r-1,89),(axis,94),(l+1,89)],warm)
    for x in [l,r]:line(a,[(x,68),(x,99)])
    # Ears on the far surface and the posterior rim, clipped by the skull.
    for k in (-1,1):
        if deg<50 or deg>130:
            dist=mix(min(deg,180-deg),[0,12,25,38,43],[30,29,25,19,16])
            if (deg<90 and k==d) or (deg>90 and k==-d):
                continue
            auricle(a,cx+k*dist,k,0)
    contour=outline(deg)
    contour[:,0]=cx+d*contour[:,0]
    poly=path(contour,True)
    # Keep the pencil stroke within the head, including spline overshoot.
    poly[:,1]=np.clip(poly[:,1],10*K,97*K)
    mask=np.zeros(a.shape[:2],'uint8')
    cv.fillPoly(mask,[poly],255)
    a[mask>0]=skin
    surface=a.copy()
    shadow=smooth((deg-43)/108)
    if shadow:
        sy=93-14*shadow
        tone=tuple(int(z) for z in np.array(skin)*(1-shadow)+np.array(warm)*shadow)
        f=smooth((deg-125)/55)
        fill(surface,[(cx-d*44,sy+22-44*f),(cx-d*20,sy+15-19*f),(cx,sy),(cx+d*24,sy-6),(cx+d*44,sy-22),(cx+d*44,110),(cx-d*44,118)],tone)
    oval(surface,cx-15,19,6,2,(216,232,255),-35)
    for k in (-1,1):
        near=k==d
        if near:
            profile=smooth((deg-40)/55)
            strength=1-smooth((deg-91)/14)
            center=mix(deg,[0,22.5,45,68,90,105],[15,4,-8,-17,-24.4,-39])
            width=mix(deg,[0,45,68,90],[16,17,15,10.7])
        else:
            profile=.68*smooth(deg/60)
            strength=1-smooth((deg-44)/16)
            center=mix(deg,[0,22,45,60],[-15,-24,-30,-38])
            width=mix(deg,[0,45,60],[16,9,5])
        eye(surface,cx+d*center,k,width,profile,strength)
    if deg<103:
        x=cx-d*mix(deg,[0,45,90,103],[0,19,32,40])
        w=5*(1-smooth((deg-86)/17))
        line(surface,[(x-d*w,84),(x,85),(x+d*w,83.6)],(110,138,183),2)
        if deg<70:line(surface,[(x-d*deg/7,75),(x-d*deg/7,76.5)],(118,147,196),2)
    cv.copyTo(surface,mask,a)
    # A continuous back-of-neck join replaces the old closed head oval.
    cutoff=99-19*smooth((deg-87)/80)
    layer=a.copy()
    cv.polylines(layer,[poly],True,ink,3,cv.LINE_AA)
    if deg>87:
        # Keep the shadow joined to the neck, without a transverse chin line.
        l0,r0=(int(l*K),int(r*K))
        layer[int(cutoff*K):,l0:r0]=a[int(cutoff*K):,l0:r0]
    a=layer
    dist=mix(deg,[0,18,45,90,115,135,157,180],[30,27,22,6,-8,-23,-27,-30])
    ear_x=cx+d*dist
    inside=smooth(deg/23)*smooth((180-deg)/28)
    region=a.copy()
    auricle(region,ear_x,d,deg)
    if inside<1:
        keep=cv.erode(mask,np.ones((3,3),'uint8'))
        col=cv.distanceTransform(keep,cv.DIST_L2,3)
        hidden=(col>inside*22*K)|((mask!=0)&(inside<.001))
        region[hidden]=a[hidden]
    a=region
    return a
