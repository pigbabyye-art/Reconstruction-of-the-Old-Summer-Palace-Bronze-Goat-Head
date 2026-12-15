import bpy,bmesh,pathlib,sys,os
sys.dont_write_bytecode=True
from mathutils import Vector
from mathutils.bvhtree import BVHTree
here=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'08_精修/05_建模/geometry'))
sys.path.insert(0,str(here))
import geometry,arms,robe
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
arms.build()
robe.build()
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
trees={}
for ob in bpy.context.scene.objects:
    bm=bmesh.new()
    bm.from_object(ob,deps)
    mesh=BVHTree.FromBMesh(bm)
    bm.faces.ensure_lookup_table()
    counted=[(i,j) for i,j in mesh.overlap(mesh) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
    trees[ob.name]=mesh
    print('mesh',ob.name,len(bm.verts),len(counted),len([e for e in bm.edges if not e.is_manifold]),bm.calc_volume(signed=True),len([e for e in bm.edges if not e.is_contiguous]))
    if len(counted)>0:
       locs=[bm.faces[i].calc_center_median() for i,j in counted]
       coords=[(round(p.x*500+400),round(1000-p.z*500),round(p.y*500+400)) for p in locs]
       print('bad:',[(min(k),max(k)) for k in zip(*coords)],coords[:5])
    bm.free()
for n in trees:
    print(n,[(m,len(trees[n].overlap(trees[m]))) for m in trees if n!=m and trees[n].overlap(trees[m])])
def aim(obj,point):
    obj.rotation_euler=(Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()
def setup():
    scene=bpy.context.scene;scene.render.engine='CYCLES'
    scene.cycles.samples=5;scene.cycles.max_bounces=2;scene.cycles.use_denoising=True
    scene.render.threads_mode='FIXED';scene.render.threads=4
    scene.world=bpy.data.worlds.new('Grey');scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.14,.17,.18,1)
    scene.render.resolution_percentage=100
    bpy.ops.object.camera_add()
    scene.camera=bpy.context.object;scene.camera.data.type='ORTHO'
    for point,size,energy in [((-2,-3,4),2,214),((2,-2,2),2.5,42),((3,3,3),1.8,157)]:
        bpy.ops.object.light_add(type='AREA',location=point)
        li=bpy.context.object
        li.data.energy=energy;li.data.size=size
        aim(li,(0,0,1))
    return scene
def draw(scene,name,view,width,focus,size):
    camera=scene.camera;camera.location=Vector(view)+Vector(focus)
    aim(camera,focus)
    camera.data.ortho_scale=width
    scene.render.filepath=str(here/(name+'.png'))
    scene.render.resolution_x,scene.render.resolution_y=size
    bpy.ops.render.render(write_still=True)
if not os.getenv("SKIP"):
    scene=setup()
    draw(scene,'newfront',(0,-3,0),1.12,(0,0,1.05),(800,568))
    draw(scene,'newangle',(-2,-3,1),1.18,(0,-.18,1.04),(740,534))
    draw(scene,'newlateral',(3,-1.2,.7),1.15,(0,-.2,.99),(670,520))
    draw(scene,"newside",(-3,-.7,.3),1.15,(0,-.2,.99),(670,520))
    draw(scene,"newdetail",(-2,-3,1),.52,(.04,-.32,.94),(840,840))
for yy in range(540,651,10):
    vals=[]
    for xx in range(350,471,10):
        contacts=[p.y*500+400 for n,b in trees.items() if not n.startswith(('R07','R08')) for p in [b.ray_cast(Vector(((xx-400)*.002,-1,(1000-yy)*.002)),Vector((0.,1.,0.)))[0]] if p]
        vals.append(round(min(contacts)) if contacts else None)
    print('CONTACT',yy,vals)
for key in ('R07_L_palm_fingers','R07_R_palm_fingers'):
    bm=bmesh.new()
    bm.from_object(bpy.data.objects[key],deps)
    print('topology check',key,bm.calc_volume(signed=True),len([e for e in bm.edges if not e.is_contiguous]))
    if key.startswith('R07_R'):
        for coords in [(458,583,225),(453,600,218),(443,613,212),(428,623,209)]:
            test=Vector(geometry.world(coords))
            ds=[]
            for vert in bm.verts:
                if (vert.co-test).length<.024:
                    q,n,f,d=trees['R09_seated_drapery'].find_nearest(vert.co)
                    ds.append(d*500*(1 if (vert.co-q).dot(n)>0 else -1))
            print('tip',coords,round(min(ds),2),round(max(ds),2))
    bm.free()
for key in ('R07_L_palm_fingers','R07_L_thumb'):
    bm=bmesh.new()
    bm.from_object(bpy.data.objects[key],deps)
    for coords in [(440,456,210),(422,443,219),(419,470,231),(444,472,217),(477,476,222),(451,447,231)]:
        test=Vector(geometry.world(coords))
        ds=[]
        for vert in bm.verts:
            if (vert.co-test).length<.030:
                q,n,f,d=trees['R08_unidentified_held_object'].find_nearest(vert.co)
                ds.append(d*500*(1 if (vert.co-q).dot(n)>0 else -1))
        if ds:print('tip rod',key,coords,round(min(ds),2),round(max(ds),2))
    bm.free()
