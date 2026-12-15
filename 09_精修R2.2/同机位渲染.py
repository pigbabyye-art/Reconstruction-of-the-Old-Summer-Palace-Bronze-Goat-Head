"""Run with blender -b -P 同机位渲染.py -- before|after|test [01 02 ...]"""
import bpy,sys,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'05_建模/geometry'))
import build as b
args=sys.argv[sys.argv.index('--')+1:]
stage=args[0]
shots=[
 ('01_整像斜视',-49.35,10.26,(0,0,.972),2.42,(1040,1190),True),
 ('02_羊首斜视',-49.35,10.26,(0,-.024,1.686),.908,(1160,1050),False),
 ('03_羊首正面',0,0,(0,0,1.692),.790,(1140,1050),False),
 ('04_口鼻侧视',90,0,(0,-.068,1.715),.813,(1140,1050),False),
 ('05_双耳俯视',9,66,(.014,-.092,1.726),.820,(1140,940),False),
 ('06_持物斜视',-49.35,10.26,(0,-.163,1.132),1.182,(1200,862),False),
 ('07_高掌近景',-12,14,(0,-.243,1.066),1.135,(1200,905),False),
 ('08_持物俯视',21,53,(0,-.240,1.107),1.21,(1200,916),False),
 ('09_反侧羊首',38,8,(0,-.031,1.673),.863,(1160,1050),False),
 ('10_整像正面',0,0,(0,0,.99),2.165,(980,1200),True),
 ('11_近耳侧视',-90,0,(0,-.046,1.715),.815,(1140,1050),False),
 ('12_口鼻近景',-62,4,(0,-.14,1.591),.529,(1200,855),False)]
if stage=='test':
    b.start();b.finish_surfaces();b.studio()
    dest=root.parent/'tmp/r22/preview'
else:
    assert stage in ('before','after')
    src=(root/'04_复核/R2.1' if stage=='before' else root/'05_建模')/'羊首完整单体.blend'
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
