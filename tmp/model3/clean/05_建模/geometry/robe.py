"""R06/R09. 一张环形放样曲面从领口连续落至座面，另加两道交领。
坐标为 R2.0 设计格 (正面X, 自上向下Y, 侧面Z)。
遮挡下的坐姿、衣纹与裁口均为复原设计，未在衣内补画脚或骨架。
"""
from math import sin, cos, pi, exp, floor, sqrt
from geometry import mesh

def _sat(x):
    return max(0., min(1., x))

def _ramp(x):
    x = _sat(x)
    return x*x*(3-2*x)

def _curve(row, u, loop=False):
    """Uniform Catmull–Rom in drawing space."""
    i = floor(u)
    v = u-i
    n = len(row)
    j = [k % n if loop else max(0,min(k,n-1)) for k in (i-1,i,i+1,i+2)]
    f = (-.5*v*(1-v)**2, 1-v*v*(2.5-1.5*v), .5*v*(1+v*(4-3*v)), -.5*v*v*(1-v))
    a,b,c,d = [row[k] for k in j]
    return tuple(f[0]*a[k]+f[1]*b[k]+f[2]*c[k]+f[3]*d[k] for k in range(3))

def _ring(y, ry, cx, z, rx, rf, rb, high=0, shoulders=0):
    out=[]
    for i in range(16):
        a = pi*i/8
        c,s = cos(a),sin(a)
        # V-neck front, dropped shoulder, one raised side of lap.
        at_knee=exp(-((i-2)/1.33)**2)
        top = y + ry*max(0.,c)**2.5 + shoulders*abs(s)**2 - high*at_knee
        out.append((cx+s*rx,top,z-c*(rf if c>=0 else rb)))
    return out

# Samples in each row proceed from centre front to the raised knee,
# back and lower knee. Rows 7–12 are the saddle between the knees.
_SECTIONS=[
    _ring(282,69,400,395,48,49,49),
    _ring(269,77,400,395,64,61,66),
    _ring(278,76,400,397,90,71,86,shoulders=6),
    _ring(293,80,400,404,132,91,103,shoulders=9),
    _ring(314,80,400,414,161,119,119,shoulders=10),
    _ring(355,74,400,417,174,132,133,shoulders=4),
    _ring(422,54,402,416,164,138,145,high=21),
    _ring(486,39,403,410,156,141,154,high=42),
    [(405,567,258),(474,531,269),(543,472,285),(566,480,336),
     (553,539,401),(544,549,474),(504,555,521),(455,556,551),
     (397,559,562),(336,561,552),(287,563,520),(254,561,472),
     (241,566,408),(244,568,355),(275,573,298),(334,571,269)],
    [(404,603,238),(479,550,246),(566,480,239),(600,482,286),
     (578,570,372),(553,599,469),(518,613,524),(462,615,554),
     (396,617,569),(333,615,557),(271,611,525),(228,604,474),
     (207,599,401),(207,596,320),(253,604,248),(330,599,237)],
    [(406,633,207),(490,566,220),(579,464,202),(621,486,237),
     (606,587,338),(571,627,452),(536,651,524),(470,659,566),
     (396,662,589),(321,660,569),(251,649,531),(201,630,469),
     (172,618,390),(173,613,291),(239,615,212),(310,615,205)],
    [(395,664,182),(496,605,198),(573,480,174),(623,487,204),
     (633,583,308),(592,651,429),(546,684,519),(476,694,574),
     (395,696,597),(313,689,582),(233,675,532),(181,658,455),
     (148,643,376),(161,636,258),(227,632,180),(301,630,174)],
    [(393,692,180),(491,646,188),(569,529,169),(634,540,210),
     (646,620,306),(606,683,436),(551,711,521),(480,719,570),
     (396,723,600),(306,713,583),(223,709,532),(173,693,451),
     (148,675,364),(162,669,255),(216,670,163),(300,661,158)],
    [(389,708,168),(497,680,189),(566,590,180),(642,593,210),
     (642,666,306),(611,712,437),(555,732,522),(481,739,574),
     (395,745,597),(304,743,580),(219,739,532),(163,724,453),
     (144,713,347),(167,707,253),(211,705,170),(314,696,156)],
    [(395,735,161),(511,718,193),(574,649,181),(645,659,209),
     (649,706,305),(611,743,438),(554,754,525),(480,762,576),
     (396,766,591),(306,766,575),(231,757,532),(170,747,459),
     (137,740,334),(162,736,236),(211,730,172),(305,725,169)],
    [(402,757,168),(520,747,191),(570,710,164),(665,719,222),
     (655,740,326),(608,763,437),(549,772,527),(478,781,569),
     (395,785,583),(316,786,570),(235,778,539),(164,767,455),
     (129,765,326),(143,757,219),(205,759,166),(303,754,183)],
    [(408,782,174),(510,774,183),(594,761,166),(679,760,210),
     (675,778,320),(603,786,444),(553,793,526),(478,797,565),
     (399,799,590),(320,800,578),(238,797,534),(154,792,438),
     (114,790,314),(115,784,212),(199,779,175),(312,779,172)],
    [(404,806,162),(521,802,178),(601,794,174),(698,789,203),
     (684,798,325),(605,809,437),(549,811,528),(479,814,571),
     (398,819,596),(318,817,578),(231,815,537),(146,816,439),
     (107,808,305),(96,805,205),(199,802,176),(310,802,166)],
    [(401,821,166),(511,822,164),(617,817,172),(714,808,207),
     (683,816,331),(599,820,446),(545,823,527),(472,823,568),
     (394,825,590),(317,825,573),(232,824,533),(147,824,429),
     (109,823,300),(90,819,205),(183,821,178),(302,822,166)]
]
for k in (0.978, .91):
    _SECTIONS.append([(400+(x-400)*k,829.9 if k>.94 else 830,390+(z-390)*k)
                      for x,y,z in _SECTIONS[18]])

def _ridge(x):
    # asymmetric lip and narrow trough of a carved pleat
    if x < -3.8 or x > 4.8:
        return 0.
    return exp(-x*x) - .86*exp(-((x-1.24)/.62)**2)

def _fall(u,p):
    """Relief in the radial direction, in design units."""
    def fan(q,w):
        return exp(-((u-q)/w)**2)
    def band(q,w):
        return exp(-((p-q)/w)**2)
    h=0.
    # Collar to waist: tension from the crossover and arm sockets.
    for sign in (-1,1):
        k = sign*u
        h += band(5.9,2.1)*(4.5*_ridge((k-1.61+.14*(p-4))/.22)
                             +3.5*_ridge((k-2.02+.07*(p-4))/.19))
        h += band(6.0,2.8)*4*_ridge((k-5.7-.32*(p-4))/.32)
        h += band(10,5.5)*(6*_ridge((k-6.35+.28*sin(p*.62))/.31)
                            +3.1*_ridge((k-5.82+.18*sin(p*.74))/.24))
        h += fan(sign*5.8,1.1)*4.6*_ridge((p-13.8-(k-5)*1.5)/.58)
        h += fan(sign*5.1,1.5)*6.3*_ridge((p-16.2+(k-5)*1.05)/.54)
        # Scapular folds arch around the back and sink under the arm.
        h += fan(sign*6.69,.74)*(4.8*_ridge((p-4.18-1.15*(k-6.9))/.39)
                                 +3.6*_ridge((p-4.95-1.56*(k-6.62))/.40))
        h += band(9.8,4.1)*3.9*_ridge((k-7.1-.18*cos((p-7)*.64))/.19)
        h += band(7.1,2.1)*6.7*_ridge((k-1.05+.27*(p-6))/.18)
        h += band(5.1,1.9)*4.2*_ridge((k-2.18+.54*(p-4))/.19)
        h += band(12.8,2.8)*3.4*_ridge((k-6.84+.08*sin(p*.77))/.23)
    h += fan(7.70,.98)*2.8*_ridge((p-13.25+.80*(u-7.02)**2)/.63)
    h += fan(-8.30,.98)*2.8*_ridge((p-13.25+.80*(u+8.98)**2)/.63)
    # Three curved, oblique falls draped from the high knee.
    if -.5<u<5.8:
        h += (band(13.4,2.45)*12.8*_ridge((u-1.48+.37*sin(.63*(p-12)))/.23)
             +band(14.35,2.67)*13.3*_ridge((u-2.28+.52*sin(.64*(p-12)))/.23)
             +band(14.1,2.92)*10.5*_ridge((u-3.08+.46*sin(.59*(p-11)))/.26)
             +band(15,2.64)*5.0*_ridge((u-3.68+.35*sin(.62*(p-11)))/.26))
        h += fan(4.1,1.09)*(7.1*_ridge((p-13.45+1.60*(u-4.52)**2)/.49)
                               +7.2*_ridge((p-14.90+1.14*(u-4.81)**2)/.54))
        h += fan(1.08,.69)*5.3*_ridge((p-14.05-1.68*(u-.55))/.56)
        h += band(12.8,1.7)*3.45*_ridge((u-1.93+.41*sin(.63*(p-12)))/.14)
        h += band(14.36,2.26)*4.3*_ridge((u-2.78+.42*sin(.60*(p-11.35)))/.17)
        h += fan(3.7,.88)*5.8*_ridge((p-12.05+1.14*(u-4.37)**2)/.41)
        h += fan(1.97,.53)*1.2*_ridge((p-11.93-.42*(u-1.65)**2)/.64)
    # Folds crossing the low knee and curving back underneath it.
    if u<1.8:
        h += fan(-1.81,1.60)*(7.3*_ridge((p-13.56+.63*(u+1.95)**2)/.58)
                              +7.5*_ridge((p-14.92+.52*(u+1.7)**2)/.61))
        h += fan(-.87,1.61)*6.6*_ridge((p-16.06+.58*(u+.72)**2)/.54)
        h += fan(-4.38,1.21)*(7.0*_ridge((p-12.4-1.31*(u+4.83))/.52)
                            +7.1*_ridge((p-13.94-1.55*(u+4.9))/.59))
        h += band(14,2.16)*5.6*_ridge((u+3.05-.44*sin(.65*p))/.21)
        h += fan(-1.20,1.06)*4.0*_ridge((p-13.16+.67*(u+1.42)**2)/.34)
        h += fan(-.89,.94)*2.5*_ridge((p-11.18-.6*(u+1.42))/.31)
        h += fan(-.66,1.02)*3.8*_ridge((p-15.44+.52*(u+.62)**2)/.31)
        h += fan(-1.46,.9)*3.0*_ridge((p-12.32+.78*(u+2.15)**2)/.46)
    # Hem: shallow flutes and a slight undercut on the stone seat.
    h += band(17.9,1.67)*(5.4*sin(u*pi*1.75+.68*p)+3.2*sin(u*pi*2.75+1.1*p))
    h += _ridge((p-17.88+.28*sin(u*pi/2))/.31)*3.
    return h*_ramp((p-.9)/2.1)*_ramp((20.-p)/1.25)

def _surface(u,p):
    ci=floor(p)
    sec = [_curve(_SECTIONS[max(0,min(20,c))],u,True) for c in (ci-1,ci,ci+1,ci+2)]
    x,y,z=_curve(sec,1+p-ci)
    u=(u+8)%16-8
    r=_fall(u,p)
    # Relief is attenuated on the crown and floor of each fold.
    dx=x-400.
    dz=z-397.
    d=sqrt(dx*dx+dz*dz)
    return (x+dx*r/d,min(830,y),z+dz*r/d+7.8*exp(-((z-155)/38)**2))

def _closed(name,rings,sub=0):
    n=len(rings[0])
    verts=[pt for ring in rings for pt in ring]
    faces=[]
    for q in range(len(rings)-1):
        for i in range(n):
            a=n*q+i
            b=n*q+(i+1)%n
            faces.append((a,b,b+n,a+n))
    for ring,base,sign in ((rings[0],0,-1),(rings[-1],len(verts)-n,1)):
        center=len(verts)
        verts.append(tuple(sum(pt[k] for pt in ring)/n for k in range(3)))
        for i in range(n):
            faces.append((base+i,base+(i+sign)%n,center))
    return mesh(name,verts,faces,'stone',sub=sub)

def _upper(u,p,offset):
    x,y,z=_surface(u,p)
    # In the first few rings the collar rests on the shoulder.
    a=(pi/2)*_ramp((p-1.)/2.75)
    return (x+offset*sin(a)*sin(u*pi/8),y-offset*cos(a),z-offset*sin(a)*cos(u*pi/8))

def _lapel(control):
    # Closed bevelled bands. An embedded underside joins the drape.
    sections=[]
    for i in range(121):
        t=9*i/60 if i<=60 else 9+10*(i-60)/60
        u,p,h=_curve(control,t)
        u0,p0,_=_curve(control,max(0.,t-.16))
        u1,p1,_=_curve(control,min(len(control)-1,t+.16))
        du,dp=u1-u0,p1-p0
        # Local slope normal measured in chart coordinates.
        q=sqrt((du*45)**2+(dp*27)**2)+.00001
        side=dp*27/q
        drop=-du*45/q
        w=1.14-.15*_ramp(p-2.9)
        w*=1-.61*_ramp((abs(i-60)-52)/8)
        h=max(h,1.)
        ring=[]
        trim=1-.15*_ramp(min(i,120-i,abs(i-60))/4)
        for a,r in ((-1,-5),(-1,h*.55),(-.92,h*.95),(-.69,h),(-.60,h*trim),
                    (-.51,h),(.50,h),(.60,h*trim),(.71,h),(.9,h*.93),(1,h*.63),(1,-5),(.3,-8),(-.5,-8)):
            ring.append(_upper(u+a*side*w*.315,p+a*drop*w*.44,r))
        sections.append(ring)
    # Split at the back seam so the two overlapping front flaps stay
    # separate solids. A shared planar scarf prevents a notch at the nape.
    middle=[(400.,y,z) for x,y,z in sections[60]]
    sections[60]=middle
    _closed('R06_inner_facing',sections[:61])
    _closed('R06_outer_facing',sections[60:])

def build():
    n=192
    steps=7
    rings=[[_surface(16*i/n,k/steps) for i in range(n)] for k in range(20*steps+1)]
    _closed('R09_seated_drapery',rings)
    inner=[(8,1.57,7),(6.3,1.60,7),(4.25,1.64,8),
           (3,1.90,9),(1.7,2.66,9),(.69,3.64,9),(.08,4.33,8),(-.61,5.08,7),
           (-1.26,5.87,5),(-1.61,6.60,1)]
    outer=[(-8,1.57,7),(-5.9,1.61,8),(-4.13,1.69,9),
           (-2.77,2.1,10),(-1.69,2.63,11),(-.79,3.45,11),(-.20,4.08,15),
           (.43,4.79,16),(1.03,5.41,12),(1.44,6.11,7),(1.71,6.47,1)]
    _lapel(inner[::-1]+[(u+16,p,h) for u,p,h in outer[1:]])
