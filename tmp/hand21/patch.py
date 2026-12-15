from pathlib import Path
p=Path('08_精修/05_建模/geometry/arms.py')
s=p.read_text()
s=s.replace('catmull(rows,4)','catmull(rows,6)').replace('s=i/48','s=i/72')
i=s.index('            w=t+')
j=s.index('            b=add(mul(u',i)
s=s[:i]+'''            # 按 D04 受力方向分成肩部悬褶、肘弯堆褶、腕根收褶。
            # 折线沿袖面走，两侧有宽坡，中缝收窄。近肩、近袖口逐渐消失。
            def tuck(x):
                return .54*exp(-((x+1.22)/1.28)**2)-exp(-x*x)
            front=.5*(1-sin(t))
            outer=.5*(1+cos(t))
            long=exp(-((s-.30)/.25)**4)
            shoulder=.11*tuck(sin(t+1.30-.55*s)/.17)
            shoulder+=.095*tuck(sin(t+.83-.56*s)/.18)
            shoulder+=.06*tuck(sin(t+.09-.64*s)/.21)
            u1=cos(t-.42)
            elbow=.14*tuck((s-.60-.145*u1)/.033)
            elbow+=.145*tuck((s-.72-.107*u1)/.031)
            elbow+=.087*tuck((s-.815-.072*u1)/.028)
            cuff=.115*tuck((s-.926+.029*cos(t+.37))/.025)
            scale=1+a*(long*shoulder+elbow*(.36+.57*front+.38*outer)+cuff)
''' +s[j:]
i=s.index('        digits=[')
j=s.index("        name='L'",i)
s=s[:i]+'''        digits=[
        [(506,459,254,13,15),(495,450,243,15,16),(481,444,237,12,13),
         (469,443,233,10,11),(459,444,230,10,10),(449,447,230,9,9),
         (444,451,232,6,7),(443,453,234,3,4)],
        [(479,457,232,9,14),(464,456,219,8,12),(448,454,214,7.7,9.8),
         (436,453,215,7.8,9),(427,452,220,7.4,8),(423,452,229,7.2,7),
         (425,453,238,6.5,6),(430,455,242,5,4),(433,456,243,2,2)],
        [(475,474,227,9,14),(460,473,212,8,12),(443,471,207,7.8,10),
         (430,470,207,7.9,9.5),(421,469,212,7.6,8),(417,469,222,7.5,7),
         (419,470,232,7,6.6),(424,471,238,5.6,5),(427,471,240,2.5,2.4)],
        [(472,490,232,8,13),(458,489,217,8,11),(442,488,211,7.5,9.3),
         (431,487,212,7.7,9),(423,486,217,7.3,8),(419,486,226,7,7),
         (421,487,235,6.6,6),(426,488,240,5.2,4.6),(430,488,241,2.4,2)],
        [(468,505,236,7,11),(455,504,224,7,10),(444,503,220,6.8,8.2),
         (435,502,220,6.7,8),(428,502,224,6.4,7.1),(425,502,230,6,6),
         (427,502,238,5.7,5.5),(431,502,242,4.6,4),(434,502,243,2,2)]]
''' +s[j:]
i=s.index('        digits=[',s.index("        name='L'"))
j=s.index("        name='R'",i)
s=s[:i]+'''        digits=[
        [(348,556,245,13,13),(359,547,236,14,14),(374,542,234,12,12),
         (389,541,235,10,10),(400,545,234,9,10),(407,551,236,8,8),
         (410,555,239,6,5),(411,557,241,2,3)],
        [(383,551,227,9,15),(400,554,218,8,12),(416,558,213,8,10),
         (429,562,210,8,9.6),(439,566,210,7.6,8.6),(449,572,213,7.5,8),
         (455,577,218,6.6,6.8),(457,581,222,5,4.4),(458,583,225,2,2)],
        [(381,567,218,9,15),(398,571,208,8,13),(416,576,202,8,10.8),
         (429,581,201,8.1,10),(439,586,202,7.6,9.6),(448,591,205,7.6,8.6),
         (451,596,210,6.8,7),(453,599,215,5,5),(453,600,218,2,2)],
        [(376,582,213,8,14),(392,587,202,8,12),(408,592,196,7.6,9.6),
         (420,597,195,7.8,9.4),(429,601,196,7.5,8.6),(436,605,199,7.2,8),
         (441,609,204,6.5,6.5),(443,612,209,5,4.6),(443,613,212,2,2)],
        [(370,595,212,7,12),(384,601,202,7,11),(398,606,195,6.7,8),
         (407,610,194,6.8,8),(416,614,195,6.4,7.8),(422,617,198,6.1,7.4),
         (426,620,202,5.5,6),(428,622,206,4.4,4.2),(428,623,209,2,2)]]
''' +s[j:]
i=s.index('    """沿四根')
j=s.index('def held_object',i)
s=s[:i]+'''    """掌骨与四指共用指根顶点，在指蹼后各自收圆。指节形状属补形。"""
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

''' +s[j:]
p.write_text(s)
