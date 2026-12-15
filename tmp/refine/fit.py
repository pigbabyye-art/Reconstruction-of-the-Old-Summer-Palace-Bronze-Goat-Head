from scipy.optimize import least_squares
import numpy as n, json
def path(*segs):
    lines=[]
    for seg in segs:
        s=n.array(seg).reshape((-1,2))
        if len(s)==3:s=n.array([s[0],(s[0]+s[1]*2)/3,(s[2]+s[1]*2)/3,s[2]])
        lines.append(bezier(s,n.linspace(0,1,255)))
    p=n.vstack(lines)
    p=p[n.argsort(p[:,1])]
    return n.interp(y,p[:,1],p[:,0])
def bezier(s,t):
    return n.stack([(1-t)**3,3*(1-t)**2*t,3*(1-t)*t*t,t**3],axis=1)@s
ctrl=n.array(json.load(open('08_精修/05_建模/双角控制点.json')),float)
y=n.arange(15,121,5)
def target(i):
    tip=8 if i else 1.8
    x1=path([340,130,331,102,313,83,290,64],[290,64,267,45,261,(32 if i else 26),246,tip])
    x2=path([246,tip,271,(29 if i else 24),289,39,314,51],[314,51,339,63,362,78,373,118])
    if not i:x1,x2=800-x2,800-x1
    if i:
        z1=path([333,133,326,85,375,53,404,34],[404,34,423,22,433,8])
        z2=path([433,8,432,33,400,59,388,81],[388,81,375,103,375,130])
    else:
        z1=path([357,121,375,55,458,56,479,1.8])
        z2=path([479,1.8,480,37,446,52,422,77],[422,77,407,93,399,112,396,138])
    return n.array([(x1+x2)/2,(z1+z2)/2,(x2-x1)/2+1.4,(z2-z1)/2+1.4])
tar=[target(i) for i in (0,1)]
def approx(c,i,param):
    t=n.linspace(0,1,1024)
    C=bezier(c,t)
    ts=n.interp(y,C[::-1,1],t[::-1])
    x,h,z=bezier(c,ts).T
    dx=n.gradient(x,y);dz=n.gradient(z,y)
    r=(param[0]*(1-ts**param[1])**param[2]+.38)*(1+.15*n.exp(-((ts-.077)/.123)**2))
    rx=r*n.sqrt(1+dx**2)*.96
    rz=r*n.sqrt(1+dz**2)*.96
    return n.array([x,z,rx,rz])
def obj(v,debug=False):
    c=ctrl.copy()
    c[:,1:3,:]=v[:12].reshape(2,2,3)
    err=[]
    for i in (0,1):
        h=approx(c[i],i,v[12:])
        e=(h-tar[i])
        if debug:
            print('x z rx rz',n.round(n.mean(abs(e),1),2))
            print(n.round(n.c_[y,h.T,tar[i].T][::4],1))
        err.extend(e.ravel())
        if not i:
            dis=.656*(h[0]-554)-.755*(h[1]-479)
            if debug:print('dis',n.round(dis[::3]*.3315,2))
            err.extend((dis+19*n.sin(n.pi*y/129))*1.1)
        else:
            err.extend((h[0]*.656-.755*h[1]-(tar[i][0]*.656-.755*tar[i][1]))*.55)
    err.extend((v[:12]-ctrl[:,1:3,:].ravel())*.42)
    err.extend((v[12:]-[18.45,1.33,1.04])*[2.2,12,15])
    return err
x0=n.r_[ctrl[:,1:3,:].ravel(),18.45,1.33,1.04]
obj(x0,True)
r=least_squares(obj,x0,max_nfev=100)
print(n.round(r.x,3))
obj(r.x,True)
