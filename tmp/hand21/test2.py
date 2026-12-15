from pathlib import Path
p=Path('08_精修/05_建模/geometry/arms.py')
s=Path('tmp/hand21/first.py').read_text()
i=s.index('            long=exp')
j=s.index('            b=add(mul(u',i)
s=s[:i]+'''            # 肘内收紧，肘外侧沿小臂展开。袖口前折回腕侧。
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
            scale=1+a*(wrap*hanging+rear+elbow*(.12+.88*front)+cuff)
''' +s[j:]
s=s.replace('for j in range(64):','for j in range(80):').replace('t=j*TAU/64','t=j*TAU/80').replace('mul(v,radius),64','mul(v,radius),80').replace('            outer=.5*(1+cos(t))\n','')
p.write_text(s)
