from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path('08_精修/05_建模/geometry').resolve()))
import bpy,bmesh,math
from mathutils import Vector, bvhtree
sys.path.insert(0,str(Path('tmp/robe21').resolve()))
import v4 as robe,geometry
bpy.ops.wm.read_factory_settings(use_empty=True)
robe.build()
for m in ['head','arms','plinth']:
    if Path('08_精修/05_建模/geometry/'+m+'.py').exists() and '--full' in sys.argv:
        try: __import__(m).build()
        except: pass
for obj in list(bpy.context.scene.objects):
 if obj.name[:3] not in ('R06','R09'):continue
 d=obj.data
 bm=bmesh.new();bm.from_mesh(d)
 a=bvhtree.BVHTree.FromBMesh(bm)
 overlap=[(i,j) for i,j in a.overlap(a) if i!=j]
 print('volume',bm.calc_volume(signed=True),'zero',sum(f.calc_area()<1e-13 for f in bm.faces),'winding',sum(not e.is_contiguous for e in bm.edges))
 print(obj.name,'verts',len(d.vertices),'ngon',sum(len(f.verts)>4 for f in bm.faces),'nonmanifold',sum(not e.is_manifold for e in bm.edges),'overlap',len(overlap),overlap[:12])
 if obj.name[:3]=='R09':
    print('overlap or reversed',[(round((i%272)/17,1),round((i//272)/9,1)) for i in set(i for i,j in overlap)][:40])
    xyz=[[400+v.co.x*500,1000-v.co.z*500,400+v.co.y*500] for v in bm.verts]
    for i in range(3):
        print(i,min(v[i] for v in xyz),max(v[i] for v in xyz))
 bm.free()
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=3
scene.cycles.use_denoising=True
scene.render.resolution_x=836
scene.render.resolution_y=736
scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('sky')
scene.world.color=(.28,.32,.35)
def aim(o,t=Vector((0,0,.92))):
 o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size in [((-1.8,-1.2,2.9),140,1.19),((.8,1.7,1.5),75,1.2),((1.4,-1.8,1.2),28,1.3)]:
 bpy.ops.object.light_add(type='AREA',location=loc)
 ob=bpy.context.object
 ob.data.energy=power
 ob.data.shape='DISK'
 ob.data.size=size
 aim(ob)
bpy.ops.object.camera_add()
cam=scene.camera=bpy.context.object
cam.data.type='ORTHO';cam.data.ortho_scale=1.466
for i,loc in enumerate([(0,-6,.9),(-5,-5,1.98),(6,-1.45,1.8),(-5,-5,1.78),(-6,-.5,1.25)]):
 if i>1 and "--all" not in sys.argv:continue
 cam.location=loc
 aim(cam,Vector((0,-.02,.845)))
 scene.render.filepath=str(Path('tmp/robe21/dr4-'+str(i)+'.png').resolve())
 bpy.ops.render.render(write_still=True)
