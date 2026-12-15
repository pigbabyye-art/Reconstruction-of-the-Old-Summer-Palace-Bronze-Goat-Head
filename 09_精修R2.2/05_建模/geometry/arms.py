"""未羊 R07、R08。沿用 R2.0 的 X、Y、Z 绘图格。高掌为像左掌。
四肢的掌指、袖口深度与背部褶皱是为完成体量所作的设计。
"""
from math import sin, cos, pi, exp, copysign, sqrt
from geometry import mesh

TAU=2*pi

def add(a,b): return tuple(x+y for x,y in zip(a,b))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def mul(a,s): return tuple(x*s for x in a)
def unit(a): return mul(a,1/max(1e-9,sqrt(sum(x*x for x in a))))
def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def sp(x,p): return copysign(abs(x)**p,x)
def loft(name,rings,mat='stone',sub=1,loop=False):
    """旋向由 geometry.mesh 统一。袖口内外共用一个闭合环形面。"""
    k=len(rings); n=len(rings[0])
    faces=[]
    for i in range(k-1+int(loop)):
        a=i*n; b=((i+1)%k)*n
        for j in range(n):
            l=(j+1)%n
            faces.append((a+j,a+l,b+l,b+j))
    verts=[p for r in rings for p in r]
    if not loop:
        for i in (0,k-1):
            idx=len(verts)
            verts.append(tuple(sum(a)/n for a in zip(*rings[i])))
            for j in range(n):
                k0=i*n+j; k1=i*n+(j+1)%n
                faces.append((idx,k1,k0) if i==0 else (idx,k0,k1))
    return mesh(name,verts,faces,mat,sub)

def oval(c,u,v,n=24,shape=.95):
    return [add(c,add(mul(u,sp(cos(t),shape)),mul(v,sp(sin(t),shape))))
            for t in (TAU*j/n for j in range(n))]

def catmull(rows,step):
    """C1 插值，控制布面从肩后翻转至垂袖下沿。"""
    for j in range(len(rows)-1):
        a,b,c,d=rows[max(0,j-1)],rows[j],rows[j+1],rows[min(len(rows)-1,j+2)]
        for i in range(step):
            t=i/step
            yield tuple(B+.5*t*(C-A+t*(2*A-5*B+4*C-D+t*(3*(B-C)+D-A)))
                        for A,B,C,D in zip(a,b,c,d))
    yield rows[-1]

# 每行依次是靠上/前一侧的悬垂导线，靠下/后导线，外袖展开向量。
# 这些导线使内弯处收束，外弯处有布量，前臂方向转至双膝上方。
HIGH=[
(501,302,411,  509,303,431,  21,  0, 0),
(515,307,382,  523,313,461,  45, -2, 0),
(531,326,363,  539,338,490,  63, -5, 0),
(542,351,349,  549,373,506,  70, -5,-1),
(547,376,346,  556,427,506,  74, -4,-2),
(548,397,341,  557,477,488,  76, -5,-7),
(544,410,331,  555,523,456,  78, -4,-13),
(539,412,319,  550,552,415,  78, -4,-21),
(533,408,309,  548,556,374,  74, -5,-28),
(521,401,303,  545,544,343,  66, -7,-35),
(510,401,295,  540,529,318,  55,-10,-41),
(500,404,284,  535,517,295,  43,-12,-41),
(497,410,280,  529,509,288,  36,-10,-34),
]
LOW=[
(295,302,407,  291,303,428,-24,  0, 0),
(284,306,379,  276,311,467,-53, -3, 0),
(269,323,359,  260,334,490,-69, -6, 0),
(253,358,349,  247,370,507,-73, -5,-2),
(247,402,350,  242,430,512,-75, -6,-2),
(247,445,351,  238,493,505,-73, -4,-4),
(250,480,346,  239,550,480,-73, -3,-9),
(255,502,332,  244,594,447,-77, -4,-17),
(267,505,315,  254,623,407,-78, -3,-28),
(283,505,296,  266,633,365,-76, -1,-37),
(301,503,284,  278,627,328,-62,  0,-42),
(318,507,276,  291,615,299,-51,  3,-46),
(326,517,267,  298,608,282,-41,  5,-41),
]
def sleeve(high):
    rows=HIGH if high else LOW
    name='R07_L' if high else 'R07_R'
    rings=[]
    for i,r in enumerate(catmull(rows,6)):
        s=i/72
        c=mul(add(r[:3],r[3:6]),.5)
        v=mul(sub(r[3:6],r[:3]),.5)
        u=r[6:]
        # 弯肘处分出数道绕袖褶，随提臂在最外侧展开，向肩部和袖边减淡。
        a=sin(pi*s)**.72
        row=[]
        for j in range(80):
            t=j*TAU/80
            # 按 D04 受力方向分成肩部悬褶、肘弯堆褶、腕根收褶。
            # 折线沿袖面走，两侧有宽坡，中缝收窄。近肩、近袖口逐渐消失。
            def tuck(x):
                return .54*exp(-((x+1.22)/1.28)**2)-exp(-x*x)
            front=.5*(1-sin(t))
            # 肘内收紧，肘外侧沿小臂展开。袖口前折回腕侧。
            wrap=exp(-((s-.58)/.325)**4)
            swing=.76*exp(-((s-.64)/.28)**2)
            side=t+.21*s-swing
            def arc(x,width):
                return tuck(sin(x)/width)*(.5+.5*cos(x))
            hanging=(.125*arc(side+1.63,.14)+.155*arc(side+.995,.145)
                     +.17*arc(side+.45,.135)+.134*arc(side-.05,.13))
            rear=.082*arc(t-1.29+.31*s,.21)+.10*arc(t-.74+.24*s,.18)
            u1=cos(t-.42)
            elbow=.116*tuck((s-.55-.195*u1)/.03)
            elbow+=.128*tuck((s-.697-.155*u1)/.031)
            elbow+=.087*tuck((s-.806-.078*u1)/.026)
            cuff=.135*tuck((s-.917+.035*cos(t+.37))/.022)
            scale=1+a*(wrap*hanging+rear+elbow*(.04+.65*front**2)+cuff)
            b=add(mul(u,sp(cos(t),.95)),mul(v,sp(sin(t),.95)))
            row.append(add(c,mul(b,scale)))
        # 袖口前抬以避开叠襟与膝头。下沿仍与袍身相接。
        shift=max(0.,min(1.,(s-.56)/.4))
        shift=shift*shift*(3-2*shift)
        delta=(-9,-9,-16) if high else (9,-7,-12)
        rings.append([add(p,mul(delta,shift)) for p in row])
    # 内翻至腕根，形成真实的袖管阴影。靠近腕根处留出可见的下垂空间。
    if high:
        c=(504,451,266); u=(41,-9,-38); v=(17,57,4)
        into=(.64,0,.77)
    else:
        c=(321,556,260); u=(-43,6,-43); v=(-14,56,12)
        into=(-.70,.03,.72)
    for dist,radius in [(-2,.78),(7,.70),(17,.64),(25,.49),(31,.30),(33,.12)]:
        rings.append(oval(add(c,mul(into,dist)),mul(u,radius),mul(v,radius),80))
    loft(name+'_draped_sleeve',rings,sub=1)
    # 略厚的翻边，在转角侧收圆，再向衣袖内退回。
    rim=[]
    for dist,radius in [(16,.88),(14,1.01),(11,1.07),(8,1.08),(6,1.075),(5,1.025),(3,1.025),(2,1.067),(-6,1.066),
                        (-10,1.04),(-12,.995),(-12,.888),(-10,.84),
                        (-4,.82),(4,.81),(11,.82)]:
        rim.append(oval(add(c,mul(into,dist)),mul(u,radius),mul(v,radius),40))
    loft(name+'_turned_cuff',rim,loop=True)

def thumb(name,rows):
    """拇指独立放样，指根与掌缘相交连接。"""
    rings=[]
    for i,r in enumerate(rows):
        prev=rows[max(0,i-1)]
        nxt=rows[min(len(rows)-1,i+1)]
        axis=unit(sub(nxt[:3],prev[:3]))
        az=unit(cross(axis,(0,1,0)))
        ay=unit(cross(az,axis))
        rings.append(oval(r[:3],mul(ay,r[3]),mul(az,r[4]),14,.84))
    loft('R07_'+name,rings,sub=1)

def hand(high):
    if high:
        # 掌背略向观者，拇指从上方绕过长物。掌缘与腕口向袖内连接。
        palm=[
        (546,456,310,  3,17,0, -12,0,13),
        (533,456,298,  4,27,0, -18,0,19),
        (517,457,282,  3,25,0, -16,0,17),
        (500,460,261,  2,24,1, -16,0,17),
        (485,467,242, -3,29,1, -16,-3,16)]
        digits=[
        [(506,459,254,13,15),(495,450,243,15,16),(481,444,237,12,13),
         (469,443,233,10,11),(459,444,230,10,10),(449,446,230,9,9),
         (444,450,232,6,7),(443,452,234,3,4)],
        [(479,457,231,9,14),(464,456,216,8,12),(448,455,212,7.65,9.1),
         (436,453,211,8.2,10),(427,449,211,7.5,8),(423,445,214,7.5,7.5),
         (422,441,219,6.8,6.6),(423,439,224,5.3,4.9),(424,439,228,2.2,2.3)],
        [(475,474,227,9,14),(460,473,212,8,12),(443,471,206,7.6,9.7),
         (430,470,205,8.2,10.2),(420,469,212,7.6,8),(415,470,222,7.5,7),
         (417,471,232,7,6.6),(422,472,238,5.6,5),(425,473,240,2.5,2.4)],
        [(472,490,232,8,13),(458,489,217,8,11),(442,488,211,7.5,9.3),
         (431,487,210,8,9.6),(423,486,217,7.3,8),(419,486,226,7,7),
         (421,487,235,6.6,6),(426,488,240,5.2,4.6),(430,488,241,2.4,2)],
        [(468,505,236,7,11),(455,504,224,7,10),(444,503,220,6.8,8.2),
         (435,502,218,7,8.7),(428,502,224,6.4,7.1),(425,502,230,6,6),
         (427,502,238,5.7,5.5),(431,502,242,4.6,4),(434,502,243,2,2)]]
        name='L'
    else:
        palm=[
        (287,548,296, 0,16,0, 11,0,13),
        (303,549,282,-3,26,-3, 18,0,18),
        (320,552,267,-4,25,-3, 17,0,15),
        (342,557,246,-5,24,-4, 16,1,16),
        (365,564,228,-7,28,-6, 14,2,16)]
        digits=[
        [(348,556,245,13,13),(359,547,236,14,14),(374,541,234,12,12),
         (390,539,235,10,10),(403,541,235,10,10),(412,545,237,8.5,8),
         (417,548,240,6,6),(418,550,242,3,3)],
        [(383,551,227,9,15),(400,554,218,8,12),(416,558,213,8,10),
         (429,562,209,8.4,10),(439,566,210,7.6,8.6),(449,572,216,7.5,8),
         (455,577,221,6.6,6.8),(457,581,226,5,4.4),(458,583,230,2,2)],
        [(381,567,218,9,15),(398,571,208,8,13),(416,576,202,8,10.8),
         (429,581,200,8.45,10.8),(439,586,202,7.6,9.6),(448,591,205,7.6,8.6),
         (451,596,210,6.8,7),(453,599,215,5,5),(453,600,219,2,2)],
        [(376,582,213,8,14),(392,587,202,8,12),(408,592,196,7.6,9.6),
         (420,597,194,8.1,10),(429,601,196,7.5,8.6),(436,605,199,7.2,8),
         (441,609,204,6.5,6.5),(443,612,209,5,4.6),(443,613,214,2,2)],
        [(370,595,212,7,12),(384,601,202,7,11),(398,606,195,6.7,8),
         (407,610,193,7.3,8.8),(416,614,195,6.4,7.8),(422,617,198,6.1,7.4),
         (426,620,202,5.5,6),(428,622,207,4.4,4.2),(428,623,211,2,2)]]
        name='R'
    carved_hand(name,palm,digits[1:],high)
    thumb(name+'_thumb',digits[0])

def carved_hand(name,palm,axes,high):
    """掌骨与四指共用指根顶点，在指蹼后各自收圆。指节形状属补形。"""
    vs=[]; fs=[]
    def push(pts):
        start=len(vs)
        vs.extend(pts)
        return list(range(start,len(vs)))
    def join(a,b):
        for i in range(len(a)):
            fs.append((a[i-1],a[i],b[i],b[i-1]))
    def section(f,k):
        p=f[k]
        d=unit(sub(f[min(len(f)-1,k+1)][:3],f[max(k-1,0)][:3]))
        v=unit(cross(d,(0.,1.,0.)))
        u=unit(cross(v,d))
        if high: v=mul(v,-1)
        return p[:3],mul(u,p[3]),mul(v,p[4])
    last=None
    for r in palm:
        row=[]
        for j in range(52):
            a=1-2*min(j+1,51-j)/26
            b=(1-abs(a)**2.45)**.5*(1 if j<25 else -1)
            row.append(add(r[:3],add(mul(r[3:6],a),mul(r[6:9],b))))
        ring=push(row)
        if last is None: fs.append(tuple(reversed(ring)))
        else: join(last,ring)
        last=ring
    paths=axes[::-1]
    for k in (0,1):
        # 每指每侧六段，侧掌的两个弧顶和三个指蹼由相邻指节环共享。
        prof=[section(f,k) for f in paths]
        row=[]
        for j in range(52):
            t=min(50-j,j)/6
            i=max(0,min(int(t),3))
            if j in (25,51):
                c,u,v=prof[3 if j==25 else 0]
                row.append(add(c,mul(u,-1 if j==25 else 1)))
                continue
            a=t-i
            w=max(0.,min(3.,t-.5))
            l=min(int(w),2); h=w-l
            c,u,v=[add(mul(x,1-h),mul(y,h)) for x,y in zip(prof[l],prof[l+1])]
            if t<.5: c=add(c,mul(u,1.88*(.5-t)))
            if t>3.5: c=add(c,mul(u,1.88*(3.5-t)))
            q=cos(pi*a)**2
            depth=1-(.39 if k else .085)*q*q
            if t<.5 or t>3.5: depth=sin(pi*(.125+.75*a))
            row.append(add(c,mul(v,depth*(1 if j<25 else -1))))
        ring=push(row)
        join(last,ring)
        last=ring
    webs=[last[51]]
    for j in (6,12,18):
        webs.extend(push([mul(add(vs[last[j]],vs[last[50-j]]),.5)]))
    webs.append(last[25])
    for i,f in enumerate(paths):
        j=i*6
        root=last[j:j+7]+[webs[i+1]]+last[44-j:51-j]+[webs[i]]
        for k in range(2,len(f)):
            c,u,v=section(f,k)
            pts=oval(c,u,v,16,.89)
            tip=push(pts[1:]+pts[:1])
            join(root,tip)
            root=tip
        fs.append(tuple(root))
    mesh('R07_'+name+'_palm_fingers',vs,fs,'stone',2)

def held_object():
    """长物仅保留体量与斜向，不设文字、卷芯或箍环。"""
    # R2.2 参照 M01、V02 的露长和斜率，绕原高掌调整物轴。
    # 斜视向左上伸出，正面维持手高与斜度。侧面进深仅是设计推定。
    # 握入端止于掌内，避免穿出指背。未给 K09 短纹添加实体结构。
    start=(160,348,237)
    end=(463,472,238)
    axis=unit(sub(end,start))
    side=unit(cross((0,0,1),axis))
    depth=unit(cross(axis,side))
    rings=[]
    for s,a,b in [(0,9,5),(.003,12,8),(.009,14,10),(.024,14.2,10.2),
                  (.20,13.8,10.1),(.67,12,9.9),(.97,11,9.4),
                  (.99,10.5,9),(1,8,7)]:
        c=add(start,mul(sub(end,start),s))
        rings.append(oval(c,mul(side,a),mul(depth,b),24,.63))
    loft('R08_unidentified_held_object',rings,'object')

def build():
    sleeve(True)
    sleeve(False)
    hand(True)
    hand(False)
    held_object()
