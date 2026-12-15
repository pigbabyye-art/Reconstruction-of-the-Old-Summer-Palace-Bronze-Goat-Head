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

# Model revision R2.2. The X displacement is single valued in each lateral
# y,z chart. Eyelids, cheek, wing of nose and split lip are in the head mesh.
face=[
(243,249,253,6),(244,242,260,15),(248,234,265,25),
(254,228,269,32),(262,220,272,36),(272,211,277,37.5),
(285,194,276,38),(298,172,269,41),(311,151,262,48.5),
(325,134,256,57.8),(342,122,250,67.1),(361,115,247,75),
(381,115,244,76),(401,124,243,69),(419,143,243,57),
(435,176,240,39),(443,202,235,22),(446,215,230,10),(446.7,222,227,3)]

def orbit(z):
    u=(z-333.4)/18.85
    lid=175.2-4.15*u-.7*u*u
    gap=max(.001,1-u*u)**.82
    return u,lid,gap

def nostril(z):
    u=(z-254.1)/8.40
    return u,241.7-5.4*u-.92*u*u
def lip(z):
    return 263.2-.28*(z-255)-.0047*(z-269)**2+1.55*g((z-259)/7)+1.62*g((z-248)/3)
def skin(t,theta,detail=True):
    z,top,bottom,w=interp(face,t)
    co=cos(theta);si=sin(theta)
    y=top+(bottom-top)*(.5-.5*co);x=w*si
    if detail:
        if co>0:
            # Round horn seats seated in the vault. The deeper root is hidden.
            y-=8.2*g((abs(x)-43)/23)*g((z-(377 if x>0 else 354))/20)*smooth(co*1.35)
            y-=2.25*g(x/17)*g((z-316)/42)*smooth(co)
            y+=1.2*g(x/7)*g((z-259)/13)*smooth(co)
        bump=0.
        if z>=248:
            u,y0,gap=orbit(z);dy=y-y0
            # Upper orbital arch, hollow, malar and cheek planes.
            bump+= 3.6*g((z-337)/23)*g((dy+16-2.5*u*u)/8.4)
            bump-= 6.25*g((z-331)/24.0)*g((dy+.6)/13.4)
            bump+= 2.8*g((z-353)/24)*g((y-195+.23*(z-345))/12.5)
            bump-= 1.8*g((z-312)/20)*g((y-216+.52*(z-308))/14)
            bump+= 1.7*g((z-318)/17)*g((y-194+.7*(z-314))/9)
            # almond-shaped lid margins melt into the brow and the cheek
            if abs(u)<1.38:
                k=max(.001,1-(u/1.38)**2)**1.3
                curve=1-u*u
                bump+= k*(3.6*g((dy+6.8*curve)/4.35)+1.88*g((dy-5.7*curve)/3.3))
                bump-= k*(1.02*g((dy+10.8*curve+.8)/2.28)+.62*g((dy-9*curve-1.6)/2.44))
        if z<358:
            # soft wing and curved tapering recess, without an applied outer ring
            u,line=nostril(z);v=y-line
            bump+=2.45*g((z-262)/11.8)*g((y-236)/11.)
            bump+=1.1*g((v+4.6)/3.3)*g(u/.97)
            bump-=3.89*g((v-.28)/3.34)*g(u/.865)
            bump-=1.02*g((z-275)/7.8)*g((y-239)/9)
            d=y-lip(z)
            bump-=2.75*g(d/2.38)*g((z-269)/22)
            bump+=1.43*g((d+5)/5.3)*g((z-264)/21)
            bump+=1.85*g((d-5.6)/3.6)*g((z-267)/15)
        x+=bump*si
    return Vector((400+x,y,z))

def surface(s,z,y,offset=0):
    k=next((i for i in range(len(face)-1) if face[i+1][0]>z),len(face)-2)
    t=k+(z-face[k][0])/(face[k+1][0]-face[k][0])
    for i in range(4):
        depth,top,bot,w=interp(face,t);t+=(z-depth)/(face[k+1][0]-face[k][0])
    a=acos(max(-.9999,min(.9999,1-2*(y-top)/(bot-top))))
    for i in range(4):
        p=skin(t,s*a)
        a=max(.003,min(pi-.003,a+(y-p.y)/max(5,(bot-top)*.5*sin(a))))
    return skin(t,s*a)+Vector((s*offset,0,0))

def relief(name,mat,locator,n=42,m=18):
    # Closed, tapered lenticular relief, parametrically registered to the skin.
    rings=[]
    for i in range(n+1):
        u=-cos(pi*(i+.23)/(n+.46))
        w=(1-u*u)**.79
        rings.append([locator(u,w*cos(tau*j/m),w*sin(tau*j/m)) for j in range(m)])
    grid(name,rings,mat)

def eye(s,side):
    def globe(u,v,d):
        z=333.4+18.85*u;_,y0,w=orbit(z)
        return surface(s,z,y0+5.72*v,1.0*w+3.30*d+.17)
    relief('R01_Eye_'+side,'eye',globe)
    def iris(u,v,d):
        x=u*.509-.082
        z=333.4+18.85*x;_,y0,w=orbit(z)
        r=(3.09*v+.28)/5.72
        h=1.0*w+3.30*sqrt(max(.01,w*w-r*r))+.17
        return surface(s,z,y0+5.72*r,h+.60*d+.025)
    relief('R01_Iris_'+side,'iris',iris,30,16)
    # Thin, tapering upper and lower eyelid margins follow the angular eye.
    for a,label in [(-1,'upper'),(1,'lower')]:
        def lid(u,v,d):
            z=333.4+18.85*u;_,y0,w=orbit(z)
            return surface(s,z,y0+a*(5.91*w+(.98 if a<0 else .66)*v),.36*w+(.91 if a<0 else .64)*d-.05)
        relief('R01_Lid_'+label+side,'copper',lid)

def muzzle(s,side):
    def naris(u,v,d):
        z=254.1+8.40*u;_,y0=nostril(z)
        return surface(s,z,y0+2.63*v*(1+.33*u),.24+.69*d)
    relief('R04_Naris_'+side,'groove',naris,34,18)
    # A single continuous curve turns around the front midline. The angle
    # runs over the chin rather than cutting through it with a straight chord.
    if s>0:return
    points=[];radii=[]
    for i in range(-60,61):
        t=i/60;z=248+48*t*t
        y=lip(z)+(265.-lip(248.))*g((z-248)/4.)
        p=surface(1 if i>0 else -1,z,y,0.)
        if i==0:p=Vector((400,265,248))
        points.append(p)
        radii.append(.09+(.63+.44*g((z-268)/13))*(1-t**6))
    tube('R04_Mouth',points,radii,'groove',12,1)

# Angles refer to the engraving view. Anatomical left is the far ear.
# Positions are in the R2.0 three-view drawing frame, not traced depths.
FAR_EAR=[(48,146,378,7,7),(63,145,389,12,10),(78,144,396,15,10),
         (93,144,400,16,9.5),(108,146.5,400,13.8,8.1),
         (120,151,396,8.2,4.7),(132,158,389,.94,.76)]
NEAR_EAR=[(47,145,378,7,7),(65,144,386,14,11),(81,149,393,19.5,11.8),
          (95,159,398.5,21.5,11.5),(105,175,402.5,20.7,10),
          (111,194,404.8,12.5,5.5),(114,214,406,.95,.86)]
def make_ear(s,side):
    guide=FAR_EAR if s==1 else NEAR_EAR
    def pt(t,a):
        x,y,z,w,r=interp(guide,t)
        p=Vector((400+s*x,y,z))
        # A two-station tangent prevents a cusp where the hanging leaf
        # bends down. The border, hollow and central rib use the same frame.
        dt=.82
        tangent=Vector(interp(guide,min(t+dt,6.))[:3])-Vector(interp(guide,max(0.,t-dt))[:3])
        tangent.x*=s;tangent.normalize()
        # Rotate the hollow with the leaf, avoiding a detached inner ridge.
        if s==1:
            f=smooth((t-1)/5)
            exterior=Vector((.30,.18+.47*f,-.96)).normalized()
        else:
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
        tube('R03_Helix_'+side+str(j),[pt(.69+f*4.95,j*(.82+.15*sin(f*pi))) for f in tt],[.1+.87*sin(pi*f)**.75 for f in tt],'crest',9,1)
    tt=[i/16 for i in range(17)]
    tube('R03_Concha_'+side,[pt(.59+f*3.62,.09+.27*sin(f*4)) for f in tt],[.06+1.26*sin(pi*f)**1.25 for f in tt],'shade',9,1)

def neck(detail):
    sections=[(166,377,39,36),(192,380,50,48),(216,383,59,60),(238,387,57,63),(255,391,54,58),(275,393,54,56),
              (302,395,57,59),(327,397,62,65),(346,398,68,72),(368,401,70,75)]
    rows=[]
    for y,z,rx,rz in sample(sections,17 if detail else 2):
        row=[]
        for j in range(80):
            a=tau*j/80;c=cos(a);s=sin(a)
            bump=0
            if detail:
                for k,h in enumerate((261,276,292,310,330)):
                    u=(y-h+(29+.09*(y-250))*(1-c)+1.57*sin(3*a+k*.56))
                    bump+=smooth((c+.09)/.96)*(.85+.15*cos(4*a-k*.9))*(1.35*g((u+2.)/6.3)-.86*g((u-2)/2.8))
                bump+=1.9*cos(4*a+.002*y)*g((y-263)/63)
            row.append((400+(rx+bump)*s,y,z-(rz+bump)*c))
        rows.append(row)
    grid('R05_Neck',rows,'copper')
def reshape():
    # Apply one monotone longitudinal remap to all facial surfaces, including
    # lid margins, nostril recesses, lip seam and philtrum. Hold the neck,
    # cheek rear and horn beds. The taper limits distortion of the nose pad.
    for obj in bpy.context.scene.objects:
        if not obj.name.startswith(('R01_','R04_')):continue
        for v in obj.data.vertices:
            x=v.co.x*500; y=1000-v.co.z*500; z=v.co.y*500+400
            # Spread the correction over the full bridge to avoid shortening
            # the chin too abruptly. Keep the front pad round.
            t=max(0.,(358-z)/115)
            u=t**1.21*smooth((y-113)/48)
            pad=g((z-248)/15)
            # easing across the orbital sidewall keeps the visible corner
            # close to the approved front projection
            temple=g((z-348)/23)*g((y-176)/23)
            dx=x*(1-.095*u-.049*temple)
            dy=y+4.35*u-3.55*smooth((y-258)/20)*g((z-275)/25)-.8*temple
            dz=z+26.2*u+.8*pad-3.9*temple
            v.co=world((400+dx,dy,dz))
        obj.data.update()
        obj['revision']='R2.2'

def build(detail=True):
    fac=13 if detail else 2; side_steps=216 if detail else 36
    grid('R01_Face',[[skin(k/fac,tau*j/side_steps,detail) for j in range(side_steps)] for k in range((len(face)-1)*fac+1)],'copper')
    neck(detail)
    if detail:
        tube('R04_Philtrum',[(400,249.8,243.07),(400,253,243),(400,257,243.42),(400,260,244),(400,263,245.77),(400,265,248)],[.08,.3,.49,.62,.6,.52],'shade',8,1)
    for s,side in ((1,'L'),(-1,'R')):
        make_ear(s,side)
        if detail:
            eye(s,side);muzzle(s,side)
    reshape()
