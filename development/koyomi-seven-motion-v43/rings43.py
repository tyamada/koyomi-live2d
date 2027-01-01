"""Fresh wrist, palm and finger sections. Transport the transverse axis with the hand."""
import mesh as g
import numpy as np
def section(a,b,across,profile,n):
    along=g.norm(b-a)
    width=g.norm(across-np.dot(along,across)*along)
    normal=np.cross(width,along)
    return g.loft([(g.mix(a,b,k),(r,h)) for k,r,h in profile],n,width,normal)
def build(p,wrist,offset):
    base=p['Rpalm'][3:6]+offset
    across=g.norm(p['Rdigit3'][:3]-p['Rdigit0'][:3])
    hand=[section(wrist,base,across,[(-.22,5,4),(0,7.3,7.3*.82),(.68,9.5,9.5*.72),(1,10,7),(1.25,8,8*.68)],16)]
    for key in ['Rdigit0','Rdigit1','Rdigit2','Rdigit3','Rthumb']:
        q=p[key];r=q[6]
        hand.append(section(q[:3]+offset,q[3:6]+offset,across,[(t,r*d,r*d) for t,d in [(-.14,.87),(0,1),(.48,.98),(.95,.84),(1.05,.55)]],10))
    return g.union(hand)
