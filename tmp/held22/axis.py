import sys
sys.argv=['x','04_复核/R2.1/未羊坐像_A.glb']
exec(open('04_复核/投影估算.py').read().split('varied=[]')[0])
q=proj(D['R07_L_palm_fingers'],p)
tip=proj(D['R08_unidentified_held_object'],p)
print(q[n.argmin(q[:,0])],tip[n.argmin(tip[:,0])])
for S,E in [([160, 348, 237], [463, 472, 238]), ([160, 346, 235], [463, 472, 238]), ([160, 346, 235], [462, 472, 238]), ([162, 347, 238], [462, 471, 238]), ([156, 346, 232], [463, 472, 238]), ([152, 345, 228], [462, 472, 238]), ([162, 348, 238], [464, 473, 239])]:
 S,E=n.array(S),n.array(E);L=n.subtract(E,S); P=proj(E,p)-proj(S,p)
 print(S,E,'L',round(n.linalg.norm(L),1),'dxy',n.round(P,1),'slope',round(n.degrees(n.arctan(P[1]/P[0])),2),'dx palm',round(q[:,0].min()-proj(S,p)[0]+3,1),'grip', n.round(S+L*((420-S[0])/L[0]),1))