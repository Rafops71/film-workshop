"""Camera of the laptop film, in plain numbers, shared by the 3D render and the step that lays the sharp screen in."""
import math
import numpy as np
TH=-math.radians(16); O=np.array([0,.110,.013]); SW,SH=.312,.195
def lid(x,y,z): return O+np.array([x,y*math.cos(TH)-z*math.sin(TH),y*math.sin(TH)+z*math.cos(TH)])
def scr(px,py): return lid((px-640)/1280*SW,-.0011,.1085+(400-py)/800*SH)
NRM=np.array([0,-math.cos(TH),-math.sin(TH)])
def near(px,py,d,yaw=0,up=0): p=scr(px,py); return tuple(p+NRM*d+np.array([yaw*d,0,up*d])),tuple(p)
KA=[(0,(-.50,-.86,.44),(-.02,.10,.09),36),(3.6,*near(640,400,.50,-.35,.12),40),(5.5,*near(930,210,.30,-.18,.05),40),(8.4,*near(800,270,.31,.10,.05),40),(10.3,*near(900,310,.28,.20,.04),40),(15.2,*near(880,380,.26,.02,.03),40),(16.9,*near(640,390,.38,-.10,.06),40),(18.4,*near(610,370,.27,-.20,.04),40),(20.9,*near(590,430,.29,-.02,.04),40),(23.4,*near(520,560,.27,.14,.05),40),(25.7,*near(600,600,.31,.10,.08),40),(28.8,(.42,-.84,.42),(.0,.11,.09),36)]
def path(K,t):
    """through (time, position, target, lens): a smooth curve that never stops dead"""
    i=0
    while i<len(K)-2 and t>=K[i+1][0]: i+=1
    a,b=K[i],K[i+1]; u=min(1,max(0,(t-a[0])/(b[0]-a[0]))); p,q=K[max(0,i-1)],K[min(len(K)-1,i+2)]
    def h(f):
        va,vb,vp,vq=[np.array(f(k),float) for k in(a,b,p,q)]; d=b[0]-a[0]; ma=(vb-vp)/max(1e-6,b[0]-p[0])*d if i else va*0; mb=(vq-va)/max(1e-6,q[0]-a[0])*d if i+2<len(K) else va*0
        return va*(2*u**3-3*u*u+1)+ma*(u**3-2*u*u+u)+vb*(-2*u**3+3*u*u)+mb*(u**3-u*u)
    return h(lambda k:k[1]),h(lambda k:k[2]),float(h(lambda k:(k[3],))[0])
def corners(t,W,H):
    p,q,l=path(KA,t); f=q-p; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); s=l/36*W; o=[]
    for x,y in((0,0),(1280,0),(1280,800),(0,800)): v=scr(x,y)-p; o.append((W/2+s*(v@r)/(v@f),H/2-s*(v@u)/(v@f)))
    return np.float32(o)
