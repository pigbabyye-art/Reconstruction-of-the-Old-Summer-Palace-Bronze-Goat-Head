import numpy as n
import json, struct, csv
from scipy.optimize import least_squares
from pathlib import Path
import sys, hashlib
asset=Path(sys.argv[1] if len(sys.argv)>1 else '05_建模/未羊坐像_A.glb')
s=asset.read_bytes()
print(asset,hashlib.sha256(s).hexdigest())
size=struct.unpack('<I',s[12:16])[0]
d=json.loads(s[20:20+size])
def pos(i):
 a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
 return n.frombuffer(s,'<f4',a['count']*3,28+size+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)*[500,-500,-500]+[400,1000,400]
D={o['name']:pos(d['meshes'][o['mesh']]['primitives'][0]['attributes']['POSITION']) for o in d['nodes']}
K=n.array([[float(r[2]),float(r[3])] for r in list(csv.reader(open('04_复核/斜视校点.csv',encoding='utf-8-sig')))[1:]])
def proj(q,pars):
 a,e=n.deg2rad(pars[:2]);ca,sa,ce,se=n.cos(a),n.sin(a),n.cos(e),n.sin(e)
 return ((q-[400,0,400])@n.array([[ca,se*sa],[0,ce],[sa,-se*ca]]))*pars[2] + pars[3:5]
# Orthographic approximation, model units from R2.0. K15 is occluded in part.
# Width/height inferred from the drawing, not an independently surveyed plinth.
base=n.array([[65,830,130],[735,830,130],[86,865,151],[75,967,140],[75,1000,140]])
def solve(k):
 return least_squares(lambda p:(proj(base,p)-k).flatten(),[-49,10,.33,2514,2967]).x
p=solve(K[13:18]);print('az el scale tx ty',p)
print('K14..K18 model minus V02, px',n.round(proj(base,p)-K[13:18],2))
varied=[]
for da in n.linspace(-n.pi,n.pi,181):
 k=K[13:18].copy()
 k[1]+=3*n.array([n.cos(da),n.sin(da)])
 varied.append(solve(k)[:2])
print('K15 perturbation 3px, min to max, NOT statistical CI:', n.min(varied,0),n.max(varied,0))
def pt(name,axis,sign=1):
 q=proj(D[name],p)
 return q[n.argmax(q[:,axis]*sign)]
for label,kl,kr,l,r in [
 ('K01 - K02',1,2,pt('R02_Horn_Left',1,-1),pt('R02_Horn_Right',1,-1)),
 ('K04 - K03 (tip ring centers)',4,3,proj(D['R03_Pinna_L'][-32:].mean(0),p),proj(D['R03_Pinna_R'][-32:].mean(0),p)),
 ('K06 - K05 (approx. mesh extrema)',6,5,pt('R01_Face',0),pt('R01_Eye_R',0,-1)),
 ('K08 - K14 (approx.)',8,14,pt('R08_unidentified_held_object',0,-1),proj(base,p)[0]),
 ]:
 print(label,'model',n.round(l-r,2),'V02',K[kl-1]-K[kr-1])
for name in ['R02_Horn_Left','R02_Horn_Right']:
 q=D[name]
 print(name,'approx. center at each horizontal slice relative to tip')
 for y in [0,8,20,40,60,80,100,119,125]:
  points=q[abs(q[:,1]-y)<1.75]
  if len(points): print(n.round(points.mean(0),1), n.round(proj(points.mean(0),p)-pt(name,1,-1),2))
