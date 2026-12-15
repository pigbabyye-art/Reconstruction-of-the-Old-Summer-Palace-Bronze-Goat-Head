"""Run with blender -b -P 同机位渲染.py -- before|after|test [01 02 ...]"""
import bpy,sys,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'05_建模/geometry'))
import build as b
args=sys.argv[sys.argv.index('--')+1:]
stage=args[0]
shots=[
 ('01_整像',-49.35,10.26,(0,0,.972),2.42,(1040,1190),True),
 ('02_斜看羊首',-49.35,10.26,(0,-.024,1.686),.908,(1160,1050),False),
 ('03_正面双角',0,0,(0,0,1.692),.790,(1140,1050),False),
 ('04_侧面口鼻',90,0,(0,-.068,1.681),.813,(1140,1050),False),
 ('05_眉眼与唇线',-55,4,(0,-.14,1.591),.53,(1200,855),False),
 ('06_掌指与袖口',-12,14,(0,-.243,1.066),1.135,(1200,905),False),
 ('07_交领与膝褶',21,12,(0,-.043,.85),1.66,(1180,958),False),
 ('08_正面全身',0,0,(0,0,.99),2.165,(980,1200),True),
 ('09_俯看双手',37,37,(.0,-.312,1.012),1.006,(1200,913),False)]
if stage=='test':
    b.start();b.finish_surfaces();b.studio()
    dest=root.parent/'tmp/refine/preview'
else:
    assert stage in ('before','after')
    src=(root/'04_复核/R2.0' if stage=='before' else root/'05_建模')/'羊首完整单体.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
    b.scene=bpy.context.scene;b.cam=b.scene.camera;b.ground=bpy.data.objects['Ground']
    dest=root/'同机位'/('精修前' if stage=='before' else '精修后')
dest.mkdir(exist_ok=True,parents=True);b.out=dest
s=b.scene;s.cycles.seed=115;s.cycles.use_animated_seed=False
def matrix(mat):
    return [list(row) for row in mat]
for name,az,el,f,sc,res,fl in shots:
    if len(args)>1 and name[:2] not in args[1:]:continue
    if stage=='test':res=tuple(round(.65*u) for u in res)
    b.shot(az,el,f,sc,res,6 if stage=='test' else 26,name,fl)
    record=dict(az=az,elev=el,focus=f,scale=sc,resolution=res,ground=fl,projection=b.cam.data.type,
        matrix=matrix(b.cam.matrix_world),lights={o.name:[matrix(o.matrix_world),o.data.energy,list(o.data.color),o.data.size] for o in s.objects if o.type=='LIGHT'},
        background=[list(s.world.node_tree.nodes.get('Background').inputs[0].default_value),s.world.node_tree.nodes.get('Background').inputs[1].default_value],
        color=[s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure],
        cycles=[s.cycles.samples,s.cycles.seed,s.cycles.max_bounces,s.cycles.diffuse_bounces,s.cycles.adaptive_threshold,s.cycles.use_denoising])
    log=dest/(name+'.json')
    log.write_text(json.dumps(record,indent=2,sort_keys=True))
    if stage=='after':
        assert log.read_bytes()==(dest.parent/'精修前'/log.name).read_bytes(),name
    print('RENDER',stage,name,flush=True)
