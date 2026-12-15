# Model revision R2.1. The X displacement is single valued in each lateral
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
    u=(z-257)/8.25
    return u,240-4.7*u-1.5*u*u
def lip(z):
    return 263.2-.32*(z-255)-.006*(z-269)**2+1.55*g((z-259)/7)
def skin(t,theta,detail=True):
    z,top,bottom,w=interp(face,t)
    co=cos(theta);si=sin(theta)
    y=top+(bottom-top)*(.5-.5*co);x=w*si
    if detail:
        if co>0:
            # Round horn seats seated in the vault. The deeper root is hidden.
            y-=7*g((abs(x)-42)/22)*g((z-(377 if x>0 else 354))/20)*smooth(co*1.35)
            y-=2.25*g(x/17)*g((z-316)/42)*smooth(co)
            y+=1.2*g(x/7)*g((z-259)/13)*smooth(co)
        bump=0.
        if z>=285:
            u,y0,gap=orbit(z);dy=y-y0
            # Upper orbital arch, hollow, malar and cheek planes.
            bump+= 4.45*g((z-337)/23)*g((dy+16-2.5*u*u)/8.4)
            bump-= 6.25*g((z-334)/20.5)*g((dy+.6)/12.5)
            bump+= 3.75*g((z-353)/23)*g((y-195+.23*(z-345))/12.5)
            bump-= 2.7*g((z-312)/20)*g((y-216+.52*(z-308))/14)
            bump+= 1.7*g((z-318)/17)*g((y-194+.7*(z-314))/9)
            # almond-shaped lid margins melt into the brow and the cheek
            if abs(u)<1.38:
                k=max(.001,1-(u/1.38)**2)**1.3
                curve=1-u*u
                bump+= k*(3.8*g((dy+6.45*curve)/3.55)+1.72*g((dy-5.7*curve)/3.1))
                bump-= k*(1.02*g((dy+10.8*curve+.8)/2.28)+.62*g((dy-9*curve-1.6)/2.44))
        if z<320:
            # soft wing and curved tapering recess, without an applied outer ring
            u,line=nostril(z);v=y-line
            bump+=3.25*g((z-263)/11.4)*g((y-236)/11.)
            bump+=1.35*g((v+4.9)/3.7)*g(u/.97)
            bump-=4.95*g((v-.4)/3.1)*g(u/.865)
            bump-=1.36*g((z-275)/6.8)*g((y-239)/9)
            d=y-lip(z)
            bump-=3.35*g(d/2.0)*g((z-269)/22)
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
        return surface(s,z,y0+5.35*v,1.18*w+2.48*d+.17)
    relief('R01_Eye_'+side,'eye',globe)
    def iris(u,v,d):
        x=u*.515-.076
        z=333.4+18.85*x;_,y0,w=orbit(z)
        r=(2.67*v+.43)/5.35
        h=1.18*w+2.48*sqrt(max(.01,w*w-r*r))+.17
        return surface(s,z,y0+5.35*r,h+.28*d-.035)
    relief('R01_Iris_'+side,'iris',iris,30,16)
    # Thin, tapering upper and lower eyelid margins follow the angular eye.
    for a,label in [(-1,'upper'),(1,'lower')]:
        def lid(u,v,d):
            z=333.4+18.85*u;_,y0,w=orbit(z)
            return surface(s,z,y0+a*(5.55*w+(.98 if a<0 else .66)*v),.36*w+(.91 if a<0 else .64)*d-.05)
        relief('R01_Lid_'+label+side,'copper',lid)

def muzzle(s,side):
    def naris(u,v,d):
        z=257+8.25*u;_,y0=nostril(z)
        return surface(s,z,y0+2.63*v*(1+.33*u),.24+.69*d)
    relief('R04_Naris_'+side,'groove',naris,34,18)
    def mouth(u,v,d):
        z=272.5+23*u
        return surface(s,z,lip(z)+v*1.02,.13+.49*d)
    relief('R04_Mouth_'+side,'groove',mouth)
    # The lower outline turns into the front of the muzzle around z=248.
    pts=[];rr=[]
    for i in range(21):
        z=248.+1.72*i/20
        p=surface(s,z,lip(z),.04)
        pts.append(p);rr.append(.25+.35*i/20)
    pts.insert(0,Vector((400,265,248)));rr.insert(0,.52)
    tube('R04_Labial_'+side,pts,rr,'groove',10,0)

