from pathlib import Path
f=Path(__file__).parent
s=(f/'proposal.py').read_text()
s=s[:s.index("    loft('R07_'+name+'_palm'")]+'''    carved_hand(name,palm,digits[1:],high)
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
            depth=(1-.60*q**2) if k>1 else (1-.12*q**2)
            edge=min(t*2,(4-t)*2,1)
            depth*=sqrt(max(0.,1-(1-edge)**2))
            if k==1: depth*=1.32
            if k==len(axes[0])-2: depth*=.65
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

'''+s[s.index('def held_object():'):]
s=s.replace("for k in range(1,len(axes[0])-1):","for k in range(1,len(axes[0])-1):").replace("for i,f in enumerate(axes):\n            p=f[k]","for i,f in enumerate(axes):\n            if len(f)<len(axes[0]): f=f[:2]+[mul(add(f[1],f[2]),.5)]+f[2:]\n            p=f[k]")
s=s.replace("sleeve(high):","sleeve(high):")
(f/'proposal.py').write_text(s)
