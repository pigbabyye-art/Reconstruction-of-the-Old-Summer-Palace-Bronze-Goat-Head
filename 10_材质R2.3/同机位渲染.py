import bpy,sys,math,json,shutil
from pathlib import Path
from mathutils import Vector
from math import radians,sin,cos
root=Path(__file__).resolve().parent
prev=root.parent/'09_精修R2.2'
args=sys.argv[sys.argv.index('--')+1:]
stage=args[0]
assert stage in ('before','after')
path=(prev if stage=='before' else root)/'05_建模/羊首完整单体.blend'
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
scene=s=bpy.context.scene
cam=scene.camera
ground=bpy.data.objects['Ground']
dest=out=root/'同机位'/('精修前' if stage=='before' else '精修后')
dest.mkdir(exist_ok=True,parents=True)
s.cycles.seed=115;s.cycles.use_animated_seed=False
def matrix(mat):
    return [list(row) for row in mat]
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
 ('12_口鼻近景',-62,4,(0,-.14,1.591),.529,(1200,855),False),
 ('13_独立小座',-30,11,(0,0,.212),1.90,(1350,615),True),
 ('14_眼周与鼻梁',-56,4,(-.067,-.125,1.591),.39,(1300,990),False),
 ('15_束腰与座沿',28,8,(.314,-.436,.194),.86,(1320,765),True),
 ('16_背面全像',151,12,(0,0,.975),2.49,(1040,1190),True)]
def shot(az=0,elev=0,focus=(0,0,1),scale=2.34,res=(640,760),samples=6,file=None,floor=False,persp=False):
    a,e=radians(az),radians(elev)
    d=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
    cam.location=Vector(focus)+d*6.5
    cam.rotation_euler=(math.pi*.5-e,0,a)
    cam.data.type='PERSP' if persp else 'ORTHO';cam.data.ortho_scale=scale
    cam.data.lens=36*6.5/scale
    scene.render.resolution_x,scene.render.resolution_y=res
    scene.cycles.samples=samples
    ground.hide_render=not floor
    if file:
        scene.render.filepath=str(out/(file+'.png'))
        bpy.ops.render.render(write_still=True)

for name,az,el,f,sc,res,fl in shots:
    if len(args)>1 and name[:2] not in args[1:]:continue
    if stage=='before' and int(name[:2])<=12:
        for ext in ['json','png']:
            original=prev/'同机位/精修后'/(name+'.'+ext)
            shutil.copyfile(original,out/original.name)
        continue
    shot(az,el,f,sc,res,26 if int(name[:2])<13 else 44,name,fl)
    record=dict(az=az,elev=el,focus=f,scale=sc,resolution=res,ground=fl,projection=cam.data.type,
        matrix=matrix(cam.matrix_world),lights={o.name:[matrix(o.matrix_world),o.data.energy,list(o.data.color),o.data.size] for o in s.objects if o.type=='LIGHT'},
        background=[list(s.world.node_tree.nodes.get('Background').inputs[0].default_value),s.world.node_tree.nodes.get('Background').inputs[1].default_value],
        color=[s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure],
        cycles=[s.cycles.samples,s.cycles.seed,s.cycles.max_bounces,s.cycles.diffuse_bounces,s.cycles.adaptive_threshold,s.cycles.use_denoising])
    log=dest/(name+'.json')
    log.write_text(json.dumps(record,indent=2,sort_keys=True))
    if stage=='after':
        assert log.read_bytes()==(dest.parent/'精修前'/log.name).read_bytes(),name
    print('RENDER',stage,name,flush=True)
