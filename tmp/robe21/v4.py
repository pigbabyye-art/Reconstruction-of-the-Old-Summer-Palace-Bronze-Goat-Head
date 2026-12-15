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
    [(393,692,180),(491,646,188),(569,529,169),(630,540,209),
     (646,620,306),(606,683,436),(551,711,521),(480,719,570),
     (396,723,600),(306,713,583),(223,709,532),(173,693,451),
     (148,675,364),(162,669,255),(216,670,163),(300,661,163)],
    [(395,712,172),(497,680,189),(573,590,175),(638,593,216),
     (642,666,306),(611,712,437),(555,732,522),(481,739,574),
     (395,745,597),(304,743,580),(219,739,532),(163,724,453),
     (144,713,347),(167,707,253),(211,705,170),(307,696,161)],
    [(397,735,175),(511,718,193),(578,649,175),(645,659,209),
     (649,706,305),(611,743,438),(554,754,525),(480,762,576),
     (396,766,591),(306,766,575),(231,757,532),(170,747,459),
     (137,740,334),(162,736,236),(211,730,172),(305,725,169)],
    [(402,757,178),(520,747,191),(585,710,174),(660,719,211),
     (655,740,326),(608,763,437),(549,772,527),(478,781,569),
     (395,785,583),(316,786,570),(235,778,539),(164,767,455),
     (129,765,326),(143,757,219),(205,759,166),(303,754,173)],
    [(405,782,177),(510,774,183),(596,761,176),(679,760,210),
     (675,778,320),(603,786,444),(553,793,526),(478,797,565),
     (399,799,590),(320,800,578),(238,797,534),(154,792,438),
     (114,790,314),(115,784,212),(199,779,175),(312,779,172)],
    [(404,806,175),(521,802,178),(601,794,174),(698,789,203),
     (684,798,325),(605,809,437),(549,811,528),(479,814,571),
     (398,819,596),(318,817,578),(231,815,537),(146,816,439),
     (107,808,305),(96,805,205),(199,802,176),(310,802,166)],
    [(401,821,166),(511,822,164),(617,817,172),(714,811,207),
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
        h += band(10,5.5)*(4.5*_ridge((k-6.35+.20*sin(p*.62))/.32)
                            +1.3*_ridge((k-5.82+.09*sin(p*.74))/.23))
        h += fan(sign*5.8,.86)*3.4*_ridge((p-13.8-(k-5)*1.5)/.58)
        h += fan(sign*5.1,1.23)*5.6*_ridge((p-16.2+(k-5)*1.05)/.54)
        # Scapular folds arch around the back and sink under the arm.
        h += fan(sign*6.69,.74)*(4.8*_ridge((p-4.18-1.15*(k-6.9))/.39)
                                 +3.6*_ridge((p-4.95-1.56*(k-6.62))/.40))
        h += band(9.8,4.1)*2.9*_ridge((k-7.1-.16*cos((p-7)*.64))/.23)
        h += band(7.1,1.84)*4.1*_ridge((k-1.05+.27*(p-6))/.21)
        h += band(5.1,1.78)*2.6*_ridge((k-2.18+.46*(p-4))/.19)
        h += band(12.8,2.8)*2.2*_ridge((k-6.84+.08*sin(p*.77))/.34)
    h += fan(7.70,.98)*2.8*_ridge((p-13.25+.80*(u-7.02)**2)/.63)
    h += fan(-8.30,.98)*2.8*_ridge((p-13.25+.80*(u+8.98)**2)/.63)
    # V02, K12 / K13 constrain the two masses. The courses below follow
    # the R2.0 front and D04 drawings, with inferred carving depths.
    if p>8.8:
        upper=h
        # High knee. Broad continuous folds turn outwards on the seat.
        # Leave the top of the knee smooth and the vertical run unbroken.
        t=_sat((p-10.)/8.)
        end=_ramp((p-14.2)/4.)
        if -.1<u<6.35:
            h+=_ramp((p-9.6)/2.9)*_ramp((19.3-p)/2.9)*(
                14.2*_ridge((u-1.31+.06*t-.94*end)/.29)
                +11.3*_ridge((u-2.50-.01*t-.38*end)/.26)
                +6.3*_ridge((u-3.32+.25*t-.33*end)/.26))
            h+=band(13.15,2.48)*6.7*_ridge((u-2.02+.23*t-.33*end)/.145)
            h+=fan(4.32,1.)*7.8*_ridge((p-12.74+1.92*(u-4.52)**2)/.57)
            h+=fan(4.11,.89)*4.9*_ridge((p-14.76+1.09*(u-4.36)**2)/.59)
        # Low knee crest rising to X ~279 Y ~620, falling to the hem
        # on either side. Carve into the uphill side of the fold only.
        if -3.72<u<2.5:
            crest=_crest(u)
            cut=_ramp((u+3.7)/1.66)*_ramp((2.23-u)/1.1)
            width=.74+.17*min(1.,(u+1.34)**2)
            h+=cut*_ramp((p-8.8)/1.48)*(
                11.6*exp(-((p-crest)/width)**2)
                -13.1*exp(-((p-crest+.66*width)/(.34*width))**2))
            h+=fan(-1.21,.69)*2.4*_ridge((p-crest-1.18)/.33)
            h+=fan(.5,.42)*3.15*_ridge((p-crest-.79)/.30)
            # Three staggered sweeps and a shorter return on the right.
            h+=fan(-2.21,.68)*5.5*_ridge((p-15.31+1.11*(u+2.72)**2)/.54)
            h+=fan(-1.72,.96)*8.1*_ridge((p-16.21+.84*(u+2.07)**2)/.50)
            h+=fan(-.64,.96)*8.2*_ridge((p-16.98+.69*(u+.72)**2)/.47)
            h+=fan(.79,.58)*6.1*_ridge((p-17.11+1.23*(u-.23)**2)/.48)
        h+=fan(-3.82,1.18)*(6.9*_ridge((p-13.31+.75*(u+3.82)**2)/.55)
                              +5.*_ridge((p-14.86+.61*(u+3.46)**2)/.54))
        # Pooling on the seat. Set off the lip with a shallow undercut,
        # preserving both the back contour and the Y=830 contact plane.
        h+=band(17.58,1.09)*(7.3*_ridge((u-1.2-.42*end)/.31)
                              +9.5*_ridge((u-2.27-.4*end)/.29)
                              +5.8*_ridge((u+2.14+.61*end)/.26))
        h+=(3.7*fan(.2,2.68)+2.6*fan(7.,1.0)+2.6*fan(-7.,1.0))*_ridge(
            (p-17.86+.18*fan(-1.35,1.12)+.48*fan(2.2,.54))/.35)
        h=upper+(h-upper)*_ramp((p-8.8)/1.35)
    return h*_ramp((p-.9)/2.1)*_ramp((20.-p)/1.25)

def _crest(u):
    return _guide(u,(-3.,16.2,14.6,12.51,10.97,10.84,11.14,11.46,
                     12.43,13.99,15.83,17.18,18.))

def _guide(u, knots):
    """Uniform half-step samples of a crease in the drapery chart."""
    t=max(0.,min(len(knots)-2.,2*(u-knots[0])))
    i=floor(t)+1
    s=t-floor(t)
    a,b,c,d=(knots[max(1,min(len(knots)-1,k))] for k in (i-1,i,i+1,i+2))
    return b+.5*s*(c-a+s*(2*a-5*b+4*c-d+s*(3*(b-c)+d-a)))

def _surface(u,p):
    ci=floor(p)
    sec = [_curve(_SECTIONS[max(0,min(20,c))],u,True) for c in (ci-1,ci,ci+1,ci+2)]
    x,y,z=_curve(sec,1+p-ci)
    u=(u+8)%16-8
    r=_fall(u,p)
    if -3.72<u<2.5 and 9.<p<16.:
        q=p-_crest(u)
        y+=exp(-((u+1.14)/1.28)**2)*(4.4*exp(-((q+.53)/.29)**2)
                                      -1.8*exp(-(q/.55)**2))
    # The low fold turns up just above its carved edge. Limit its
    # forward reach to the drawing envelope.
    dx=x-400.
    dz=z-397.
    d=sqrt(dx*dx+dz*dz)
    return (x+dx*r/d,min(830,y),z+dz*r/d+8.8*exp(-((z-155)/38)**2))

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
        w*=1-.22*_ramp((abs(i-60)-52)/8)
        h=max(h,1.)-3.8*_ramp((abs(i-60)-52)/8)
        ring=[]
        trim=1-.32*_ramp(min(i,120-i,abs(i-60))/4)
        for a,r in ((-1,-5),(-1,h*.55),(-.92,h*.95),(-.74,h),(-.60,h*trim),
                    (-.51,h),(.50,h),(.60,h*trim),(.74,h),(.9,h*.93),(1,h*.63),(1,-5),(.3,-8),(-.5,-8)):
            ring.append(_upper(u+a*side*w*.315,p+a*drop*w*.44,r))
        sections.append(ring)
    # Split at the back seam so the two overlapping front flaps stay
    # separate solids. A shared planar scarf prevents a notch at the nape.
    middle=[(400.,y,z) for x,y,z in sections[60]]
    sections[60]=middle
    _closed('R06_inner_facing',sections[:61])
    _closed('R06_outer_facing',sections[60:])

def build():
    n=272
    steps=9
    rings=[[_surface(16*i/n,k/steps) for i in range(n)] for k in range(20*steps+1)]
    _closed('R09_seated_drapery',rings)
    inner=[(8,1.57,7),(6.3,1.60,7),(4.25,1.64,8),
           (3,1.90,9),(1.7,2.66,9),(.69,3.64,9),(.08,4.33,8),(-.61,5.08,8),
           (-1.24,5.85,5),(-1.59,6.53,1)]
    outer=[(-8,1.57,7),(-5.9,1.61,8),(-4.13,1.69,9),
           (-2.77,2.1,10),(-1.69,2.63,11),(-.79,3.45,11),(-.20,4.08,15),
           (.43,4.79,16),(1.03,5.41,11),(1.44,6.11,7),(1.71,6.47,1)]
    _lapel(inner[::-1]+[(u+16,p,h) for u,p,h in outer[1:]])
