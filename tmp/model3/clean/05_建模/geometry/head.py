"""Hand-defined continuous sweeps for the cranium, muzzle, orbital relief and ears.
All dimensions are editable drawing-space parameters. The hidden surfaces are inferred.
"""
from geometry import *
from math import exp,sqrt,atan2,acos,copysign,floor
import math
tau=2*pi
def g(x):return exp(-x*x)
def smooth(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
def interp(rows,t):
    i=min(len(rows)-2,max(0,int(t)))
    v=t-i
    a,b,c,d=[rows[max(0,min(len(rows)-1,k))] for k in (i-1,i,i+1,i+2)]
    return tuple(v1+.5*v*(v2-v0+v*(2*v0-5*v1+4*v2-v3+v*(3*(v1-v2)+v3-v0))) for v0,v1,v2,v3 in zip(a,b,c,d))

# transverse profiles: depth, top of section, lower contour, half breadth
face=[
(243,254,257,4),(244,247,263,13),(248,237,267,25),
(254,229,269,33),(262,221,272,37.4),(272,211,278,39.5),
(285,197,278,39.8),(298,174,272,43.8),(311,150,266,50),
(325,133,259,60.7),(342,121,253,70.6),(361,115,248,76),
(381,115,244,76),(401,124,243,69),(419,143,243,57),
(435,176,240,39),(443,202,235,22),(446,215,230,10),(446.7,222,227,3)]
def skin(t,theta,detail=True):
    z,top,bottom,w=interp(face,t)
    co=cos(theta);si=sin(theta)
    y=top+(bottom-top)*(.5-.5*co)
    x=w*si
    if detail:
        # Nasal bridge, cheeks, brow, orbit and soft depression at the commissure.
        bump= (4.7*g((z-339)/23)*g((y-157+.18*(z-337))/6)
            -3.9*g((z-337)/16)*g((y-175+.16*(z-337))/9.3)
            +3.0*g((z-345)/26)*g((y-194)/11)
            -2.3*g((z-299)/16)*g((y-222)/16)
            +2.6*g((z-269)/12)*g((y-238)/14))
        bump-=3.0*g((y-(267-.26*(z-257)))/2.5)*g((z-270)/23)
        bump-=1.65*g((z-260)/11)*g((y-239+.34*(z-260))/3.3)
        bump+=.7*g((z-358)/38)*g((theta%tau-pi)/1.2)*cos(29*theta+.115*z)
        x+=bump*si;y-=bump*co
        y-=2.6*g(x/12)*g((z-310)/31)*smooth(co)
    return Vector((400+x,y,z))
def normal(t,theta):
    v=skin(t+.003,theta)-skin(t-.003,theta)
    w=skin(t,theta+.002)-skin(t,theta-.002)
    return w.cross(v).normalized()
# 3D coordinates at the projected y,z on each visible side
def surface(s,z,y,offset=0):
    k=next((i for i in range(len(face)-1) if face[i+1][0]>z),len(face)-2)
    t=k+(z-face[k][0])/(face[k+1][0]-face[k][0])
    for i in range(3):
        depth,top,bot,w=interp(face,t);t+=(z-depth)/(face[k+1][0]-face[k][0])
    a=acos(max(-.9999,min(.9999,1-2*(y-top)/(bot-top))))
    for i in range(3):
        p=skin(t,s*a)
        a=max(.003,min(pi-.003,a+(y-p.y)/max(5,(bot-top)*.5*sin(a))))
    return skin(t,s*a)+normal(t,s*a)*offset

def eye(s,side):
    def yz(u):
        return 332+19.1*u,175-4.3*u-.4*u*u
    def mid(u,h=0,shift=0):
        z,y=yz(u)
        return surface(s,z,y+shift,h)
    n=28
    def orbit(name,mat,rad,h,depth,tilt=0):
        rings=[]
        for j in range(15):
            a=pi*(j+.03)/14.06;v=cos(a);r=sin(a)
            ring=[]
            for k in range(40):
                b=tau*k/40;u=r*cos(b)*rad
                z,y=yz(u)
                y+=r*h*sin(b)*(1-.24*u*u)+tilt
                ring.append(surface(s,z,y,depth*v+1.0))
            rings.append(ring)
        grid('R01_'+name+side,rings,mat)
    orbit('Eye_', 'eye',1.015,8.25,4.45)
    # Lines integrated into the lids. No white sclera / painted pupils.
    for sign,lab in ((-1,'upper'),(1,'lower')):
        p=[];rr=[];q=[];qr=[]
        for j in range(n+1):
            f=j/n;u=f*2-1;w=sin(pi*f)**.79
            p.append(mid(u,1.35+w*.16,sign*w*(8.4 if sign<0 else 6.3)))
            rr.append(.48+w*(2.52 if sign<0 else 1.36))
            q.append(mid(u,.38,sign*w*(13.35 if sign<0 else 10.45)+1.3*sign))
            qr.append(.08+.64*w)
        tube('R01_Lid_'+lab+side,p,rr,'copper',10,0)
        tube('R01_Lidline_'+lab+side,q,qr,'shade',8,0)
    p=[mid(-.07+.486*math.cos(tau*j/36),5.34+.21*(sin(tau*j/36)**2),3.48*sin(tau*j/36)) for j in range(36)]
    midp=mid(-.07,6.18)
    grid('R01_Iris_'+side,[[midp+(v-midp)*k-Vector((s*drop,0,0)) for v in p] for k,drop in ((.05,0),(.44,.05),(.92,.05),(1.02,.26),(.9,2.9),(.03,3.7))],'iris')

def muzzle(s,side):
    # Swept alar rim and recessed dark bronze hollow, independent of the lip position.
    def nostril(a,r,lift):
        z=261+8.25*cos(a)*r
        y=240.5-4.2*cos(a)*r+3.69*sin(a)*r*(1+.36*cos(a))
        return surface(s,z,y,lift)
    ringrows=[(.04,-2.2),(.92,-2),(1.3,-.8),(1.45,.22),(1.26,1.85),(1.05,1.98),(.88,1.13),(.82,-1.25)]
    grid('R04_Alar_'+side,[[nostril(2*pi*j/32,r,h) for j in range(32)] for r,h in ringrows],'copper',1)
    grid('R04_Naris_'+side,[[nostril(2*pi*j/32,r,h) for j in range(32)] for r,h in ((.05,.77),(.75,.86),(1,.92),(.94,-.95),(.05,-1.4))],'groove')
    # Lip relief runs from the front split to the cheek.
    path=[];rads=[];low=[];lw=[]
    for j in range(31):
        f=j/30;z=248+47*f;y=min(266.68,266.28-.28*(z-257)+1.55*g((z-261)/6))
        path.append(surface(s,z,y,.27))
        rads.append(.08+1.13*(1-f**3))
        low.append(surface(s,z,y+3.32*smooth(f*4.1),.06))
        lw.append(.09+1.15*sin(pi*f))
    path.insert(0,Vector((400,267.05,247.88)))
    rads.insert(0,.94)
    path[1].x=400+s*1.35
    tube('R04_Mouth_'+side,path,rads,'groove',9,0)
    tube('R04_Lip_'+side,low,lw,'copper',10,0)

def make_ear(s,side):
    # A folded leaf with a deep concha. Rim and inner crease follow the same sweep.
    guide=[(47,145,378,7,7),(65,144,386,14,11),(83,149,396,20,12),
       (99,159,410,23.8,12.2),(111,177,428,21,10),(119,196,444,13.5,6),(123,214,456,.95,.86)]
    def pt(t,a):
        x,y,z,w,r=interp(guide,t)
        p=Vector((400+s*(x-8.5*g((t-4.34)/1.02)),y,z))
        tangent=Vector(interp(guide,t+.003)[:3])-Vector(interp(guide,t-.003)[:3])
        tangent.x*=s;tangent.normalize()
        exterior=Vector((s*.58,.21,-.92)).normalized()
        n,b=axes(tangent,exterior);b*=s
        u=sin(a);v=cos(a)
        curvature=(.72*u*u-.34)*w*smooth(t*.8)
        if v>0:curvature-=r*1.03*(1-u*u)**1.6*smooth(t)
        return p+n*(curvature+r*v)+b*w*u
    rings=[[pt(k/6,tau*j/32) for j in range(32)] for k in range(37)]
    grid('R03_Pinna_'+side,rings,'copper')
    for j in (-1,1):
        tt=[i/20 for i in range(21)]
        tube('R03_Helix_'+side+str(j),[pt(.69+f*4.95,j*(.82+.15*sin(f*pi))) for f in tt],[.12+1.38*sin(pi*f)**.6 for f in tt],'crest',9,1)
    tt=[i/16 for i in range(17)]
    tube('R03_Concha_'+side,[pt(.59+f*3.62,.09+.27*sin(f*4)) for f in tt],[.06+1.85*sin(pi*f) for f in tt],'shade',9,1)

def neck(detail):
    sections=[(166,377,39,36),(192,380,50,48),(216,383,59,60),(238,387,57,63),(255,391,54,58),(275,393,54,56),
              (302,395,57,59),(327,397,62,65),(346,398,68,72),(368,401,70,75)]
    rows=[]
    for y,z,rx,rz in sample(sections,9 if detail else 2):
        row=[]
        for j in range(80):
            a=tau*j/80;c=cos(a);s=sin(a)
            bump=0
            if detail:
                for k,h in enumerate((263,276,290,306,324)):
                    u=(y-h+25*(1-c)+1.15*sin(3*a+k*.56))
                    bump+=smooth((c+.08)/.88)*(1.03*g((u+2)/4)-.73*g((u-2)/2.1))
                bump+=.36*sin(27*a+.037*y)*g((y-236)/50)
            row.append((400+(rx+bump)*s,y,z-(rz+bump)*c))
        rows.append(row)
    grid('R05_Neck',rows,'copper')
def build(detail=True):
    fac=6 if detail else 2; side_steps=96 if detail else 36
    grid('R01_Face',[[skin(k/fac,tau*j/side_steps,detail) for j in range(side_steps)] for k in range((len(face)-1)*fac+1)],'copper')
    neck(detail)
    if detail:
        tube('R04_Philtrum',[(400,253.4,243.07),(400,257,243),(400,260,243.3),(400,263,244),(400,266,246.68),(400,267,248)],[.11,.63,.8,.83,.87,.72],'shade',8,1)
    for s,side in ((1,'L'),(-1,'R')):
        make_ear(s,side)
        if detail:
            eye(s,side);muzzle(s,side)
            # Low-relief tooling following the cheek, without added decorative motifs.
            for k,(z,y,dz,dy,bend) in enumerate([(304,214,19,-25,-2),(306,219,23,-24,-1),(310,223,16,-17,1),(336,225,20,-23,3),(339,229,19,-18,2),(348,228,16,-14,2),(350,133,15,12,1),(359,128,15,12,1),(292,216,9,-14,-2),(280,231,8,6,-1),(279,236,9,5,0)]):
                ff=[j/9 for j in range(10)]
                tube('R01_Chisel_'+side+str(k),[surface(s,z+u*dz,y+dy*u+bend*sin(u*pi),-.11) for u in ff],[.03+.42*sin(pi*u)**.68 for u in ff],'copper',7,0)

