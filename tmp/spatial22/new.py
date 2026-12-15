import sys
if len(sys.argv)<2:sys.argv.append("08_精修/05_建模/未羊坐像_A.glb")
exec(open('08_精修/04_复核/投影估算.py').read().split('varied=[]')[0])
legs=['R07_L_palm_fingers','R07_L_thumb','R08_unidentified_held_object','R07_L_turned_cuff','R07_R_draped_sleeve']
for name,pts in D.items():
    a=proj(pts,p)
    q=n.array([a[n.argmin(a[:,0])],a[n.argmax(a[:,0])],a[n.argmin(a[:,1])],a[n.argmax(a[:,1])]])
    print(name,'minX, maxX, minY, maxY, mean',n.round(n.append(q.flatten(),a.mean(0)),2))
for i,pt in enumerate([[198,357,184],[423,445,214],[440,456,210],[455,470,222],[484,483,244]]):
    xy=proj(n.array(pt),p)
    if not i:zero=xy
    delta=xy-zero
    print(pt,xy,delta, n.linalg.norm(delta),n.rad2deg(n.arctan2(*delta[::-1])))
