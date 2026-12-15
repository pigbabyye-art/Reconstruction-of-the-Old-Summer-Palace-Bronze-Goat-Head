"""Reproduce R2.1 and R2.2 measurements in the same scene and K14–K18 scale."""
from pathlib import Path
from occlusion import check,unpack,draft
import numpy as np
import csv, math, json
here=Path(__file__).resolve().parent
K={r['编号']:np.array([float(r['V02_X']),float(r['V02_Y'])]) for r in csv.DictReader((here/'斜视校点.csv').open(encoding='utf-8-sig'))}
az=-49.35; el=10.26; scale=.331512663
def proj(v):
    return draft('',v,None,az,el,scale)[1][:,:2]
def summary(p):
    data=p.read_bytes()
    r=check(data,az,el,scale)
    objs={k:v for k,v,t in unpack(data)}
    def ear(side):
        # Average the verified final 32-point ring. A maximum-y query
        # would silently switch to the lower border when the ear is raised.
        ring=objs['R03_Pinna_'+side][-32:]
        assert np.ptp(ring,axis=0).max()<2.5
        return ring.mean(0)
    far,near=ear('L'),ear('R')
    def pt(k,sign):
        q=proj(objs[k]);return q[np.argmax(q[:,0]*sign)]
    face=objs['R01_Face']
    eye=pt('R01_Eye_R',-1)
    nose=pt('R01_Face',1)
    grip=pt('R08_unidentified_held_object',-1)
    ledge=proj(np.array([[65,830,130]]))[0]
    tips=proj(np.vstack([far,near]))
    r['ear_tips_drawing']=[far.tolist(),near.tolist()]
    r['K04-K03']=(tips[0]-tips[1]).tolist()
    r['K06-K05']=(nose-eye).tolist()
    r['K08-K14']=(grip-ledge).tolist()
    r['K06-K04']=(nose-tips[0]).tolist()
    r['nose_z']=face[:,2].min()
    r['side_eye_center_to_nose_z']=objs['R01_Eye_R'][:,2].mean()-face[:,2].min()
    return r
old=summary(here/'R2.1/未羊坐像_A.glb')
new=summary(here.parent/'05_建模/未羊坐像_A.glb')
source={k:(K[k[:3]]-K[k[-3:]]).tolist() for k in ('K04-K03','K06-K05','K08-K14','K06-K04')}
source['K09-K08']=(K['K09']-K['K08']).tolist()
source['upper_edge_deg']=math.degrees(math.atan2(*source['K09-K08'][::-1]))
drawing={'hand_object_dx':(468-313.95)*.376,'axis_deg':math.degrees(math.atan2(483-394,536.5-317))}
out={'V02':source,'M01':drawing,'R2.1':old,'R2.2':new}
print(json.dumps(out,indent=2));(here/'三项量测.json').write_text(json.dumps(out,indent=2))
with (here/'三项量测.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['对照项','参照','参照读数','R2.1','R2.2','单位'])
    for k,label in [('K04-K03','远、近耳尖'),('K06-K05','眼外尖至鼻端'),('K08-K14','座角至持物外端'),('K06-K04','远耳尖至鼻端')]:
        for j in [0,1]:
            w.writerow([label+('横差','纵差')[j],'V02 '+k,*[round(i[k][j],2) for i in [source,old,new]],'px'])
    w.writerow(['投影轴线角度','M01 估读',round(drawing['axis_deg'],2),round(old['object']['axis_deg'],2),round(new['object']['axis_deg'],2),'°'])
    w.writerow(['外端至高掌指缘横距','M01 估读',round(drawing['hand_object_dx'],2),old['hand_object_dx'],new['hand_object_dx'],'px'])
    w.writerow(['远耳可见面积占自身投影','仅作遮挡检查','',old['far']['visible_percent'],new['far']['visible_percent'],'%'])
    w.writerow(['可见长物横宽','仅作遮挡检查','',old['object']['width'],new['object']['width'],'px'])
    w.writerow(['正侧视眼部平均进深与鼻端之差','仅作模型量测','',round(old['side_eye_center_to_nose_z'],2),round(new['side_eye_center_to_nose_z'],2),'图纸格'])
