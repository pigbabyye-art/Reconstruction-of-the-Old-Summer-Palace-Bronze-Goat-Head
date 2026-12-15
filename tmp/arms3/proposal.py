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
    for i,r in enumerate(catmull(rows,4)):
        s=i/48
        c=mul(add(r[:3],r[3:6]),.5)
        v=mul(sub(r[3:6],r[:3]),.5)
        u=r[6:]
        # 弯肘处分出数道绕袖褶，随提臂在最外侧展开，向肩部和袖边减淡。
        a=sin(pi*s)**.72
        row=[]
        for j in range(64):
            t=j*TAU/64
            w=t+.27*sin(t*2+.7*s)+.37*sin(5*s-1.4)+(.26 if high else -.11)
            # 沟底比坡面窄，折线随曲面变化，不使用不透明贴条。
            grooves=(.27*sin(w*6+.4*s)+.36*cos(w*9+2*s)
                     -.88*exp(-((1+sin(w*8-1.2*s))*2.9)**2))
            # 袖弯处额外的受压弧褶
            k=s+.075*cos(t+.9)+.02*sin(t*2)
            crease=exp(-((k-.78)/.033)**2)-.62*exp(-((k-.735)/.046)**2)
            crease+=.6*exp(-((k-.9)/.02)**2)
            rake=s+.18*cos(t-.78)+.04*sin(3*t)
            pinch=exp(-((rake-.64)/.022)**2)-.55*exp(-((rake-.594)/.044)**2)
            pinch+=.85*exp(-((rake-.71)/.024)**2)
            scale=1+a*(.167*grooves-.142*crease-.095*pinch)
            b=add(mul(u,sp(cos(t),.95)),mul(v,sp(sin(t),.95)))
            row.append(add(c,mul(b,scale)))
        # 袖口前抬以避开叠襟与膝头；下沿仍与袍身相接。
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
        rings.append(oval(add(c,mul(into,dist)),mul(u,radius),mul(v,radius),64))
    loft(name+'_draped_sleeve',rings,sub=1)
    # 略厚的翻边，在转角侧收圆，再向衣袖内退回。
    rim=[]
    for dist,radius in [(16,.88),(14,1.01),(11,1.07),(8,1.08),(6,1.075),(5,1.025),(3,1.025),(2,1.067),(-6,1.066),
                        (-10,1.04),(-12,.995),(-12,.888),(-10,.84),
                        (-4,.82),(4,.81),(11,.82)]:
        rim.append(oval(add(c,mul(into,dist)),mul(u,radius),mul(v,radius),40))
    loft(name+'_turned_cuff',rim,loop=True)

def fingers(name,rows):
    """材料统一，指尖与掌边用重叠体过渡，分指曲面保留可编辑性。"""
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
        (485,467,242, -3,29,1, -16,-3,16),
        (470,474,232, -8,33,2, -15,-4,18),
        (452,479,227, -9,30,3, -11,-3,15),
        (443,481,225, -7,24,3, -9,-2,11),
        (439,482,225, -3,13,2, -5,-2,6)]
        digits=[
        [(503,458,252,15,17),(493,447,240,15,15),(479,444,232,12,12),
         (465,441,228,11,11),(455,443,226,10,10),(447,446,227,8,9),(443,449,230,5,6),(442,450,232,2,3)],
        [(486,462,234,14,14),(469,460,223,12,12),(452,456,216,10,11),
         (443,454,215,9,11),(435,455,218,9,10),(430,458,224,8,9),(429,460,231,7,8),(432,462,237,5,6),(434,462,239,2,3)],
        [(477,476,228,14,14),(461,474,217,12,12),(444,472,211,10,11),
         (434,471,210,10,10),(424,472,214,10,10),(421,474,221,9,9),(421,476,230,8,8),(425,476,236,5,6),(428,476,238,2,3)],
        [(474,489,232,13,14),(459,489,219,11,12),(444,488,214,10,10),
         (433,488,214,9,10),(426,490,218,9,9),(423,493,224,9,8),(423,495,230,7,7),(427,495,235,5,5),(430,495,237,2,2)],
        [(468,497,235,11,11),(454,501,226,10,11),(443,502,221,9,9),
         (434,504,221,8,8),(429,506,225,7,8),(428,508,231,7,7),(430,509,237,5,5),(434,509,240,2,3)]]
        name='L'
    else:
        palm=[
        (287,548,296, 0,16,0, 11,0,13),
        (303,549,282,-3,26,-3, 18,0,18),
        (320,552,267,-4,25,-3, 17,0,15),
        (342,557,246,-5,24,-4, 16,1,16),
        (365,564,228,-7,28,-6, 14,2,16),
        (383,571,216,-7,31,-8, 12,2,18),
        (399,578,211,-8,27,-7, 9,2,15),
        (407,582,210,-6,21,-6, 5,2,8),
        (412,583,208,-2,10,-3, 3,1,5)]
        digits=[
        [(350,555,245,14,13),(363,547,236,13,13),(376,544,232,11,12),
         (386,545,233,10,11),(397,550,233,9,10),(405,557,234,8,9),(409,562,236,5,5),(410,565,237,2,3)],
        [(383,557,226,14,14),(401,559,216,12,13),(418,563,211,10,11),
         (432,568,205,10,11),(441,573,201,9,10),(449,578,198,8,8),(454,583,196,6,6),(455,585,195,3,3)],
        [(382,569,217,14,15),(400,573,207,12,13),(418,577,202,11,11),
         (430,582,197,10,11),(439,586,193,9,10),(446,592,190,9,9),(449,596,189,6,6),(450,598,189,3,3)],
        [(378,580,212,13,13),(394,585,202,12,12),(410,590,196,10,11),
         (422,594,191,10,10),(432,598,188,9,10),(439,603,186,8,8),(441,608,186,5,5),(441,609,187,3,3)],
        [(371,589,212,11,12),(386,596,202,10,11),(399,601,196,9,10),
         (409,605,191,9,9),(418,608,189,8,8),(423,612,189,7,7),(426,614,189,4,4),(427,615,190,2,2)]]
        # 低掌稍向袍面收指。
        for i in range(1,5):
            digits[i]=[(x,y+(i+.7)*1.4*(j/7)**2,z+17*(j/7)**2,r,h)
                       for j,(x,y,z,r,h) in enumerate(digits[i])]
        name='R' 
    carved_hand(name,palm,digits[1:],high)
    fingers(name+'_thumb',digits[0])

def carved_hand(name,palm,axes,high):
    """沿四根指轴共同放样。横向连续分槽，让指根在掌背处逐渐消隐。
    各指的控制点定义长度、屈曲和指尖收圆。手指间保留石雕连接。
    """
    count=32
    rings=[]
    # 使用同一圈顶点从腕部过渡到指尖，U 轴指向小指，V 轴指向掌心。
    for r in palm[:5]:
        row=[]
        for j in range(count*2):
            a=1-2*min(j,2*count-j)/count
            b=(1-abs(a)**2.45)**.5*(1 if j<count else -1)
            row.append(add(r[:3],add(mul(r[3:6],a),mul(r[6:9],b))))
        rings.append(row)
    for k in range(1,len(axes[0])-1):
        row=[]
        # 共享指槽可保证四指之间连续；拇指为独立体量。
        points=[]
        for i,f in enumerate(axes):
            if len(f)<len(axes[0]): f=f[:2]+[mul(add(f[1],f[2]),.5)]+f[2:]
            p=f[k]
            d=unit(sub(f[k+1][:3],f[k-1][:3]))
            v=unit(cross(d,(0.,1.,0.)))
            if high: v=mul(v,-1)
            points.append((*p[:3],*mul(v,p[4])))
        points=[sub(mul(points[0],2),points[1])]+points+[sub(mul(points[3],2),points[2])]
        for j in range(count*2):
            t=4*min(j,2*count-j)/count
            x=4.5-t
            a=int(x);b=x-a
            p=add(mul(points[a],1-b),mul(points[a+1],b))
            q=cos(pi*t)**2
            depth=(1-.47*q**2) if k>1 else (1-.07*q**2)
            edge=min(t*2,(4-t)*2,1)
            depth*=sqrt(max(0.,1-(1-edge)**2))
            if k==1: depth*=1.35
            if high and k>3: depth*=.85
            if k==len(axes[0])-2: depth*=.72
            corr=max(0.,(k-(len(axes[0])-5))/3)
            # 指尖收弧，刻槽沿指节逐步加深。
            p=add(p[:3],mul((.9,-1,-2.) if high else (-4.4,-3.3,-.7),corr*q**1.5*(.05+.9*edge) if not high else corr*q**1.5*(2-edge)))+p[3:]
            pos=add(p[:3],mul(p[3:],depth*(1 if j<count else -1)))
            row.append(pos)
        rings.append(row)
    # 封住四指末端的截面，不用跨越不同指尖的扇形三角面。
    n=count*2
    vs=[p for ring in rings for p in ring]
    fs=[]
    for k in range(len(rings)-1):
        for j in range(n):
            a=k*n+j;b=k*n+(j+1)%n
            fs.append((a,b,b+n,a+n))
    fs.append(tuple(range(n))[::-1])
    u=n*(len(rings)-1)
    fs.append((u,u+1,u+n-1))
    for j in range(1,count-1):
        fs.append((u+j,u+j+1,u+n-j-1,u+n-j))
    fs.append((u+count-1,u+count,u+count+1))
    mesh('R07_'+name+'_palm_fingers',vs,fs,'stone',1)

def held_object():
    """长物仅保留体量与斜向，不设文字、卷芯或箍环。"""
    start=(198,357,184); end=(484,483,244)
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
