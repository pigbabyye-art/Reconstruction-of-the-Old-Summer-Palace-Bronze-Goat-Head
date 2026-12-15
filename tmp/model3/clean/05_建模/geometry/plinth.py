"""R10–12. Sweep the section on a rounded rectangle. No holes or fittings assumed."""
from geometry import *
import math
def course(name,profile,mat):
    rows=[]
    for y,overhang,r in profile:
        w=335-overhang;d=270-overhang
        row=[]
        for k,(sx,sz) in enumerate(((1,-1),(1,1),(-1,1),(-1,-1))):
            for i in range(8):
                t=(k-1+i/7)*pi/2
                row.append((400+sx*(w-r)+r*cos(t),y,400+sz*(d-r)+r*sin(t)))
        rows.append(row)
    ob=grid(name,rows,mat)
    ob.data.polygons[-2].use_smooth=False
    ob.data.polygons[-1].use_smooth=False
    return ob
def build(detail=True):
    top=[(830,3,4),(830.15,1.8,5),(831.1,.51,5.5),(832.5,0,5.5),(841.5,0,5.5),
         (842.9,.3,5),(844,1.2,5),(845,3.05,4.9),(845.5,3.05,4.9),(846.1,.7,5),(847,.38,5),
         (849,.54,5),(850,1.6,5),(850.4,3.6,5),(851,3.7,5),(851.6,2,5),(853,1.88,5),
         (855,3,5),(858.5,5.9,5),(862,11,5),(864,16,5),(865,21,5)]
    low=[(967,12,4),(967.35,10.85,5),(968.5,10,5),(976.25,10,5),(977,11.5,5),
         (977.5,11.5,5),(978.1,10,5),(993,10,5),(994,11.2,5),(994.8,10.2,5),
         (997.9,10,5),(999,10.5,4.7),(1000,12.5,4)]
    if not detail:
        top=[top[i] for i in (0,3,4,15,-1)]
        low=[low[i] for i in (0,2,10,-1)]
    course('R10_Top',top,'edge')
    n=36 if detail else 8
    course('R11_Cove',[(865+102*t/n,21+72*(t/n)*(1-t/n),5.7) for t in range(n+1)],'base')
    course('R12_Foot',low,'edge')

