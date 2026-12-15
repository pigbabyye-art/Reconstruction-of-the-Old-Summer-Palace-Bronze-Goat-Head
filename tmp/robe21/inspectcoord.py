import sys
sys.dont_write_bytecode=True
sys.path.insert(0,'08_精修/05_建模/geometry')
import types
g=types.ModuleType('geometry')
g.mesh=None
sys.modules['geometry']=g
import robe
for i in range(-16,11):
 u=i*.2
 p=robe._guide(u,(-3.,16.0,14.8,12.9,10.83,11.03,11.52,11.66,12.62,14.05,15.51,17.08,18.))
 print(f'{u:5.1f} {p:5.2f}',*((('%.0f %.0f %.0f   '%robe._surface(u,p+d))) for d in (-.6,0.,.6,1.)))
for i in range(9,19):
 print('u:2 p=',i,*((('%.0f %.0f %.0f   '%robe._surface(u,i))) for u in (1.25,1.5,1.75,2.0,2.25,2.5,2.75)))
