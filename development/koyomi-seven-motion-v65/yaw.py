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
[(0,10),(-15,12),(-30,22),(-36,38),(-34,60),(-36,67),(-40,71),(-37,79),(-34,85),(-30,96),(-19,95),(-7,90),(8,84),(22,77),(35,64),(40,46),(34,28),(20,15)],
[(0,10),(-16,14),(-30,26),(-35,43),(-34,57),(-33,65),(-33,72),(-31,80),(-26,88),(-19,95),(-11,94),(1,91),(12,84),(21,78),(31,63),(36,44),(31,28),(17,14)],
[(0,10),(-17,14),(-30,28),(-34,45),(-32,59),(-29,69),(-26,76),(-20,83),(-13,90),(0,92),(13,90),(20,83),(26,76),(29,69),(32,59),(34,45),(30,28),(17,14)]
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
def auricle(a,x,sign,deg,reverse=False):
    # Rim, inner fold and cavity drawn in ear-local artwork coordinates.
    rear=smooth((deg-95)/40)
    tip=smooth((deg-138)/42)
    narrow=1-.25*rear+.25*tip
    def xy(points):
        return [(x+sign*u*narrow, y) for u,y in points]
    open_rim=np.array([[-5.1,65],[-2,61.5],[2.5,61],[5.6,65],[5.1,71],[2.2,76],[-2.3,79.4],[-6,79.3]])
    edge=np.array([[-3.5,62],[-2.4,60],[.1,61],[5.3,65],[5.6,70],[2.1,75],[-.7,78.4],[-2.7,76]])
    turned=np.array([[-4,64],[0,62],[3,62.5],[5,66],[4,72],[1,78],[-2,81],[-5,81]])

    if reverse:
        turned=np.array([[-3,62.5],[0,62],[4,64],[5,81],[2,81],[-1,78],[-4,72],[-5,66]])
    # Trace the posterior left helix in the original neck coordinate system.
    if x<54 and deg>135:
        left=np.array([[-4,64],[-1,62],[1.3,62.6],[3.2,66.4],[2.2,72],[-.5,77.5],[-4,81],[-7.3,81.8]])
        if reverse:
            left=left[[2,1,0,7,6,5,4,3]]*[-1,1]
        turned=left
    rim=xy((1-tip)*((1-rear)*open_rim+rear*edge)+tip*turned)
    fill(a,rim,skin)
    def color(rgb,f):
        return tuple(int(u+f*(v-u)) for u,v in zip(skin,rgb))
    shade=color((136,163,228),1-.6*tip)
    fold=color((74,96,162),(1-.64*rear)*(1-tip))
    fill(a,xy([(-2.8+rear,69),(0,65),(3.8,67),(3.6,72),(-.7,76),(-4+3*rear,75)]),shade)
    line(a,xy([(-4+2*rear,66),(-1,63),(2,63),(4,66)]),color((223,242,255),1-.7*rear),5)
    line(a,xy([(-3+2*rear,69),(-.5,65),(2,65),(3.5,67)]),fold,3)
    line(a,xy([(-.8,66),(-2+3*rear,69),(-.3+2*rear,72),(-4+4*rear,75)]),fold,4)
    line(a,xy([(-4+3*rear,77),(-.5,77),(3,73)]),color((208,231,255),1-.55*rear),4)
    if rear:
        mid1=(x-sign*.6,71)
        mid2=(x-sign*1.2,67)
        t=smooth(tip)
        def close_point(point,v):
            return (np.array(point)*(1-t)+t*((1-v)*np.array(rim[-1])+v*np.array(rim[0])))
        line(a,[rim[-1],close_point(mid1,.38),close_point(mid2,.68),rim[0]],color((84,102,145),rear),3)
    line(a,rim,color((63,77,114),.82+.16*tip),3)
def nape(a,mask,cx,axis,d,deg,l,r):
    # Top of the head shadow and its lower edge on the neck, sampled separately.
    rear=smooth((deg-128)/52)
    side=smooth((deg-40)/50)
    oblique=smooth((deg-90)/45)
    profile=np.array([112,108,103,95,85,77,75,76,73,65,56])
    quarter=np.array([100,98,96,95,91,81,78,76,72,66,56]) if d>0 else np.array([100,98,90,79,76,74,73,71,67,62,54])
    back=np.array([51,58,69,75,78,79,78,75,69,58,51])
    heights=((1-oblique)*profile+oblique*quarter)*(1-rear)+rear*back
    band=np.zeros_like(mask)
    border=[(cx+d*x,y) for x,y in zip(range(-40,41,8),heights)]
    fill(band,border+[(cx+45*d,115),(cx-45*d,115)],255)
    band[mask==0]=0
    band[:]=np.rint(band*smooth((deg-42)/48))
    # The neck is a fixed plate. Only the cast shadow crosses it.
    neck_y=np.array([101,98,93,89,87,90,94])
    ob_y=[100,95,92,88,84,87,90] if d>0 else [95,92,90,88,87,89,91]
    neck_y=neck_y*(1-oblique)+np.array(ob_y)*oblique
    neck_y=neck_y*(1-rear)+np.array([96,93,91,90,91,93,96])*rear
    neck_y=neck_y*side+np.array([90,92,94,95,94,92,90])*(1-side)
    y,x=np.indices((99*K,(r-l-1)*K),dtype=np.float32)
    xpos=x/K+l+.5
    inner=band[:,l*K+2:r*K-2]
    visible=mask[:,l*K+2:r*K-2]==0
    join=visible & (y>72*K) & (y/K<np.interp(d*(xpos-axis),np.arange(-12,13,4),neck_y))
    inner[join]=255
    alpha=cv.GaussianBlur(band[52*K:],(15,15),2.7)[:,:,None].astype('f')/255
    rgb=a[52*K:]
    alpha*=((rgb[:,:,0:1]>150)&(rgb[:,:,0:1]<225))
    alpha[-6*K:]*=np.array([smooth((98-y)/4) for y in np.arange(93,99,1/K)])[:,None,None]
    rgb[:]=rgb*(1-alpha)+np.array([145,173,235])*alpha
offsets={1:[0,0,.25,-3,0],-1:[0,0,3,2.75,0]}
def head(j,yaw):
    phi=(45*j-yaw+180)%360-180
    deg=abs(phi);d=1 if phi>=0 else -1
    l,r=necks[j]
    axis=(l+r)/2
    cx=axis+3.68*(sin(j*pi/4)-sin(radians(phi)))
    a=np.full((99*K,130*K,3),255,'uint8')
    cv.rectangle(a,(l*K,65*K),(r*K,99*K),skin,-1)

    for x in [l,r]:line(a,[(x,68),(x,99)])
    # Ears on the far surface and the posterior rim, clipped by the skull.
    for k in (-1,1):
        if deg<50 or deg>130:
            dist=mix(min(deg,180-deg),[0,12,25,38,43],[30,29,25,19,16])
            if (deg<90 and k==d) or (deg>90 and k==-d):
                continue
            auricle(a,cx+k*dist,k,180 if deg>90 else 0)
    contour=outline(deg)
    contour[:,0]=cx+d*contour[:,0]
    poly=path(contour,True)
    # Keep the pencil stroke within the head, including spline overshoot.
    poly[:,1]=np.clip(poly[:,1],10*K,97*K)
    mask=np.zeros(a.shape[:2],'uint8')
    cv.fillPoly(mask,[poly],255)
    a[mask>0]=skin
    nape(a,mask,cx,axis,d,deg,l,r)
    surface=a.copy()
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
    cutoff=99-19*smooth((deg-55)/51)
    layer=a.copy()
    cv.polylines(layer,[poly],True,ink,3,cv.LINE_AA)
    if deg>55:
        # Keep the shadow joined to the neck, without a transverse chin line.
        l0,r0=(int(l*K),int(r*K))
        band=layer[:,l0:r0]
        retain=np.clip((cutoff*K-np.arange(99*K))/10+.5,0,1)[:,None,None]
        band[:]=np.rint(retain*band+(1-retain)*a[:,l0:r0])
    a=layer
    dist=mix(deg,[0,18,45,90,115,135,157,180],[30,27,22,6,-8,-23,-27,-30])
    delta=mix(deg,[0,45,90,135,180],[0,0,0,1,0]) if d<0 else mix(deg,[0,45,90,135,180],[0,1,.25,-.2,0])
    ear_x=cx+d*(dist+delta)+mix(deg,[0,45,90,135,180],offsets[d])
    # Ease the projected ear travel near the central crossing.
    if j==5:ear_x-=.052*yaw*(1-smooth(abs(yaw)/17))
    inside=smooth(deg/25)*smooth((180-deg)/39)
    region=a.copy()
    if j in (2,3,6):
        ear_x-=(.065 if j==3 else .045)*yaw*(1-smooth(abs(yaw)/23))
    auricle(region,ear_x,d,deg,True)
    if j in (2,3,6):ear_colour(region,a,j,ear_x,yaw)
    if j==5:
        oblique_ear(region,a,ear_x,yaw)
        align_rim(region,a,yaw)

    if inside<1:
        keep=cv.erode(mask,np.ones((3,3),'uint8'))
        col=cv.distanceTransform(keep,cv.DIST_L2,3)
        # Clip the same rim at the scalp, with subpixel coverage.
        depth=inside*22*K
        alpha=np.clip((depth-col+1)/2,0,1)
        alpha[mask==0]=1
        alpha[mask!=0]*=min(1,depth/2)
        area=slice(54*K,84*K)
        region[area]=a[area]+(region[area].astype('f')-a[area])*alpha[area,:,None]
    if j==4:
        posterior_light(region,yaw,cx,ear_x)
        posterior_light(region[:,::-1],-yaw,130-cx,130-ear_x,True)
    shade_neck(region,j,yaw)
    connect(region,j,l,r,mask)
    return region

@lru_cache(None)
def collar(j):
    strip=cv.imread(f'art/base{j}.png')[:6,20:150]
    return cv.resize(strip,(130*K,6*K),interpolation=cv.INTER_CUBIC)
def connect(region,j,l,r,mask):
    # Continue the original colour field into the neck. Do not move the collar.
    src=collar(j).astype('f')
    lo,hi=l*K+3,r*K-2
    patch=region[92*K:,lo:hi]
    vals=src[0,lo:hi]
    end=src[2,lo:hi]
    yy=(np.arange(len(patch))/K+92)[:,None,None]
    weight=np.clip((yy-92)/6,0,1)
    weight=weight*weight*(3-2*weight)
    slope=np.clip((end-vals)/2,-2,2)
    ramp=np.clip(vals+(yy-99)*slope,0,255)
    # Protect the moving chin and its antialiased edge.
    protect=cv.dilate(mask,np.ones((6,6),'uint8'))[92*K:,lo:hi]
    weight=weight*((protect[:,:,None]==0)|(patch[:,:,0:1]>130))
    weight[-K:]=1
    patch[:]=np.rint(patch*(1-weight)+ramp*weight)
    # Match the first subpixel of the collar even on the two outline strokes.
    for x in (l,r):
        edge=slice(x*K-4,x*K+4)
        p=region[96*K:,edge]
        w=np.linspace(0,1,len(p))[:,None,None]
        w[-K:]=1
        p[:]=np.rint(p*(1-w)+src[0,edge]*w)

@lru_cache(None)
def posterior_surface(right=False):
    tex=cv.imread('art/posterior.png') if not right else cv.flip(cv.imread('art/rear-right.png'),1)
    if right:tex=cv.addWeighted(tex,1.2,cv.GaussianBlur(tex,(3,3),.8),-.2,0)
    h,w=tex.shape[:2]
    y,x=np.mgrid[:h*K,:w*K].astype('f')
    u=(x+.5)/K+20
    v=(y+.5)/K+50
    def ramp(t):
        t=np.clip(t,0,1)
        return t*t*(3-2*t)
    mask=ramp((u-21)/5)*ramp((53-u)/8)*ramp((v-51)/9)*ramp((91-v)/7)
    border=np.interp(v,[60,65,70,75,80,84],[34.5,36.4,37.6,39.6,42.5,46])
    movable=ramp((border-u+1)/4)*ramp((v-59)/5)*ramp((84-v)/4)
    return tex,x,y,mask,movable.astype('f')

def posterior_light(a,yaw,cx,ear_x,right=False):
    # Follow the ear at the outer edge, and the head at its attachment.
    t=abs(yaw)
    span=21 if right else 20
    if t>=span:return
    tex,x,y,mask,movable=posterior_surface(right)
    rim=ear_x-cx+30 if yaw>0 else 30-mix(t,[0,12,25],[30,29,25])
    shift=(cx-65)+rim*movable
    dst=a[50*K:92*K,20*K:54*K]
    # Align the outer silhouette before interpolating the shading.
    art_edge=(tex[:,:,0]<155).argmax(1)
    src_edge=np.interp((y[:,0]+.5)/K-.5,np.arange(len(tex)),art_edge)
    edge=(dst[:,:,0]<155).argmax(1)/K
    delta=np.clip(edge-src_edge,-2,2)
    correction=cv.GaussianBlur(delta[:,None],(1,9),2).reshape(-1,1)
    k=smooth(t/11)*np.clip(1-(x/K-edge[:,None]-1)/5,0,1)
    shift=(shift*(1-k)+correction*k).astype('f')
    sample=cv.remap(tex,(x+.5)/K-.5-shift,(y+.5)/K-.5,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    w=(mask*(1-smooth(t/span)))[:,:,None]
    dst[:]=np.rint(dst*(1-w)+sample*w)

@lru_cache(None)
def nape_palette(j):
    ref=cv.imread(f'art/nape{j}.png')
    sample=cv.resize(ref,(52*K,31*K),interpolation=cv.INTER_CUBIC)
    y,x=np.mgrid[68*K:99*K,36*K:88*K].astype('f')/K
    l,r=necks[j]
    def ease(t):
        t=np.clip(t,0,1)
        return t*t*(3-2*t)
    # Exclude line art and the white exterior from the colour field.
    def tone(img):
        b,g,red=cv.split(img.astype('f'))
        return ease((red-182)/42)*ease((red-b-17)/27)
    w=ease((x-l)/3)*ease((r-x)/3)*ease((y-69)/8)*ease((98-y)/3)
    if j==4:
        w=ease((x-l)/2)*ease((r-x)/2)*ease((y-69)/8)*ease((98-y)/3)
    return sample,w*cv.erode(tone(sample),np.ones((5,5),'uint8')),tone

def shade_neck(a,j,yaw):
    if j not in range(2,7):return
    ref,mask,tone=nape_palette(j)
    part=a[68*K:99*K,36*K:88*K]
    attenuation=.35 if j==3 else .50
    strength=1.0 if j in (4,5) else .94
    weight=(mask*tone(part)*(strength-attenuation*smooth(abs(yaw)/45)))[:,:,None]
    part[:]=np.rint(part*(1-weight)+ref*weight)

@lru_cache(None)
def oblique_sample():
    tex=cv.imread('art/oblique.png')
    tex=cv.addWeighted(tex,1.22,cv.GaussianBlur(tex,(3,3),.75),-.22,0)
    y,x=np.mgrid[51*K:85*K,55*K:108*K].astype('f')/K
    return tex,x,y

def oblique_ear(region,a,ear_x,yaw):
    if abs(yaw)>=28:return
    tex,x,y=oblique_sample()
    # Local axes follow the moving helix. At neutral the anchor is 83.25.
    strength=1-smooth(abs(yaw)/28)
    u=x-(ear_x-83.25)
    v=y-1.55*smooth(abs(yaw)/15)
    def ease(q):
        q=np.clip(q,0,1)
        return q*q*(3-2*q)
    alpha=ease((u-70)/4)*ease((x-70)/4)*ease((89.8-u)/2.3)*ease((v-52)/5)*ease((83-v)/4)
    sample=cv.remap(tex,u-69-.375,v-50-.375,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    dst=region[51*K:85*K,55*K:108*K]
    behind=a[51*K:85*K,55*K:108*K]
    # Protect the skull outline and background when the ear reaches the edge.
    coverage=ease((behind[:,:,2].astype('f')-110)/98)*ease((238-behind[:,:,0].astype('f'))/36)
    w=(alpha*coverage*strength)[:,:,None]
    dst[:]=np.rint(dst*(1-w)+sample*w)

@lru_cache(None)
def rim_data():
    ref=cv.imread('art/rim.png')
    y,x=np.mgrid[40*K:94*K,77*K:105*K].astype('f')/K
    hi=cv.resize(ref,(28*K,54*K),interpolation=cv.INTER_CUBIC)
    edge=105-(hi[:,::-1,0]<210).argmax(1)[:,None]/K
    # Profile of the neutral projected skull, without the auricle.
    neutral=np.interp(y[:,0],np.arange(40,94,2),[94.03,94.25,94.51,94.66,94.5,94.32,94.03,93.78,93.58,93.39,93.14,92.82,92.55,92.5,92.5,92.5,92.45,92.11,91.75,91.15,90.34,89.53,88.27,87.03,85.54,83.84,82.18])[:,None]
    def ramp(t):
        t=np.clip(t,0,1)
        return t*t*(3-2*t)
    fade=ramp((y-43)/13)*ramp((90-y)/11)
    ref=cv.addWeighted(ref,1.23,cv.GaussianBlur(ref,(3,3),.75),-.23,0)
    return ref,x,y,edge.astype('f'),neutral.astype('f'),fade,ramp

def align_rim(region,a,yaw):
    if abs(yaw)>=18:return
    ref,x,y,edge,neutral,fade,ramp=rim_data()
    strength=1-smooth(abs(yaw)/18)
    dest=region[40*K:94*K,77*K:105*K]
    base=a[40*K:94*K,77*K:105*K]
    current=105-(base[:,::-1,0]<210).argmax(1)[:,None].astype('f')/K
    current=cv.GaussianBlur(current,(1,13),3)
    shift=(edge-neutral)*strength*fade
    dist=x-current-shift
    u=x-shift*ramp((dist+6)/4)
    moved=cv.remap(dest,(u-77)*K,(y-40)*K,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    drift=(current+shift-edge)*smooth(abs(yaw)/4)
    sampled=cv.remap(ref,x-drift-77-.375,y-40-.375,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    w=(ramp((dist+5)/2)*strength*fade)[:,:,None]
    dest[:]=np.rint(moved*(1-w)+sampled*w)

@lru_cache(None)
def ear_reference(j):
    tex=cv.imread(f'art/ear{j}.png')
    tex=cv.addWeighted(tex,1.20,cv.GaussianBlur(tex,(3,3),.8),-.20,0)
    y,x=np.mgrid[47*K:88*K,16*K:96*K].astype('f')/K
    return tex,x,y

def ear_colour(region,base,j,ear_x,yaw):
    span=20 if j==3 else 26
    if abs(yaw)>=span:return
    tex,x,y=ear_reference(j)
    def ease(t):
        t=np.clip(t,0,1)
        return t*t*(3-2*t)
    # Map the helix and the lobe around their local pivot as the cheek turns.
    anchor,left={2:(69,51),3:(37.3,29),6:(52,35)}[j]
    u=x-(ear_x-anchor)
    t=smooth(abs(yaw)/16)
    v=y-(2.3 if j==3 else -.55)*t
    u-=t*{2:-1.0,3:.4,6:1.25}[j]
    if j==2:
        w=ease((u-56)/5)*ease((82-u)/4)*ease((v-53)/5)*ease((84-v)/3)
    elif j==3:
        w=ease((u-32)/1.8)*ease((48-u)/4)*ease((v-51)/4)*ease((82-v)/4)
    else:
        w=ease((u-40)/5)*ease((64-u)/5)*ease((v-54)/5)*ease((84-v)/3)
    sample=cv.remap(tex,u-left-.375,v-46-.375,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    target=region[47*K:88*K,16*K:96*K]
    skull=base[47*K:88*K,16*K:96*K].astype('f')
    keep=ease((skull[:,:,2]-120)/93)*ease((235-skull[:,:,0])/30)
    weight=(w*keep*(1-smooth(abs(yaw)/span)))[:,:,None]
    target[:]=np.rint(target*(1-weight)+sample*weight)
