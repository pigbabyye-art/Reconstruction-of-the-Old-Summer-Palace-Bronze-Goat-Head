exec(open('tmp/spatial22/base.py').read())
def smooth(x):return n.clip(x,0,1)**2*(3-2*n.clip(x,0,1))
g=lambda x:n.exp(-x*x)
def reshape(pts):
 x,y,z=(pts-[400,0,0]).T
 t=n.maximum(0.,(358-z)/115)
 u=t**1.21*smooth((y-113)/48)
 pad=g((z-248)/15)
 temple=g((z-348)/23)*g((y-176)/23)
 dx=x*(1-.095*u-.049*temple)
 dy=y+4.35*u-3.55*smooth((y-258)/20)*g((z-275)/25)-.8*temple
 dz=z+26.2*u+.8*pad-3.9*temple
 return n.c_[400+dx,dy,dz]
for key in ('R01_Face','R01_Eye_R','R04_Mouth'):
 d=reshape(D[key]);pr=proj(d,p)
 if key=='R01_Eye_R':eye=pr[pr[:,0].argmin()]
 if key=='R01_Face':nose=pr[pr[:,0].argmax()]
 a=pr[pr[:,1].argmax()]
 print(key, 'upper right',pr[pr[:,0].argmax()], 'lower right',a)
far=proj(n.array([536,157,384]),p)
near=proj(n.array([289,214,403]),p)
print('far-near',far-near,'ref',K[3]-K[2])
print('far-eye',far-eye,'ref',K[3]-K[4])
print('mouth-eye',a-eye,'ref',K[6]-K[4])
print('nose-eye',nose-eye,'ref',K[5]-K[4])
print('nose-far',nose-far,'ref',K[5]-K[3])
