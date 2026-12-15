from pathlib import Path
f=Path(__file__).parent/'proposal.py'
s=f.read_text()
s=s.replace('x=4.5-t','x=4.5-t')
s=s.replace('depth=(1-.60*q**2) if k>1 else (1-.12*q**2)','depth=(1-.47*q**2) if k>1 else (1-.07*q**2)')
s=s.replace('if k==1: depth*=1.32','if k==1: depth*=1.35\n            if high and k>3: depth*=.85')
s=s.replace('if k==len(axes[0])-2: depth*=.65','''if k==len(axes[0])-2: depth*=.72
            corr=max(0.,(k-(len(axes[0])-5))/3)
            # 指尖收弧，刻槽沿指节逐步加深。
            p=add(p[:3],mul((.9,-1,-2.) if high else (-5.2,-4,-.7),corr*q**1.5*(2-edge)))+p[3:]''')
s=s.replace('depth*=sqrt(max(0.,1-(1-edge)**2))','depth*=sqrt(max(0.,1-(1-edge)**2))')
s=s.replace('(435,504,221,8,8),(431,506,224,7,8),(431,508,230,7,7),(435,508,234,5,5),(439,507,236,2,3)','(434,504,221,8,8),(429,506,225,7,8),(428,508,231,7,7),(430,509,237,5,5),(434,509,240,2,3)')
s=s.replace('(479,439,228,12,12)','(479,444,232,12,12)').replace('(465,436,224,11,11),(455,438,221,10,10),(447,441,222,8,9),(443,444,225,5,6),(442,445,227,2,3)','(465,441,228,11,11),(455,443,226,10,10),(447,446,227,8,9),(443,449,230,5,6),(442,450,232,2,3)')
s=s.replace('scale=1+a*(.143*grooves-.12*crease)','''rake=s+.18*cos(t-.78)+.04*sin(3*t)
            pinch=exp(-((rake-.64)/.022)**2)-.55*exp(-((rake-.594)/.044)**2)
            pinch+=.85*exp(-((rake-.71)/.024)**2)
            scale=1+a*(.167*grooves-.142*crease-.095*pinch)''')
f.write_text(s)
