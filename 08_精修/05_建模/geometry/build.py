"""Build the sculpture from editable profiles. Run with Blender --background."""
import bpy,bmesh,math,sys,json,csv,os,time,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import horns,head,plinth,robe,arms
from geometry import *
from mathutils import Vector
from math import radians
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
scene=None
out=root/'渲染'
out.mkdir(exist_ok=True)
log=root/'复核';log.mkdir(exist_ok=True)
def start(coarse=False):
    global scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    bpy.context.preferences.filepaths.save_version=0
    for cache in [slots,groups]:cache.clear()
    scene.unit_settings.system='NONE'
    scene['model']='R2.1'
    scene['drawing']='R2.0 | H = 1000 relative units = 2 Blender units'
    scene['note']='Interpretive reconstruction, not a historical measurement'
    scene['variant']='A'
    plinth.build(not coarse);robe.build();arms.build();head.build(not coarse);horns.build(not coarse)
    if coarse:
        for ob in scene.objects:
            for mod in ob.modifiers:
                if mod.type=='SUBSURF':mod.levels=0;mod.render_levels=0
    bpy.context.view_layer.update()
def variant(b):
    for ob in scene.objects:
        if ob.type!='MESH' or ob.name[:3] not in ['R06','R07','R09']:continue
        original=ob['surface']
        ob.data.materials[0]=material(('shade' if original=='fold' else 'copper') if b else original)
    scene['variant']='B' if b else 'A'
    bpy.context.view_layer.update()
def export(b=False):
    variant(b)
    name='未羊坐像_'+('B' if b else 'A')+'.glb'
    bpy.ops.export_scene.gltf(filepath=str(root/name),export_format='GLB',export_yup=True,export_apply=True,export_extras=True,export_materials='EXPORT',export_cameras=False,export_lights=False,export_animations=False)
    if b:
        (root/'variants').mkdir(exist_ok=True)
        (root/'variants'/name).write_bytes((root/name).read_bytes())

def audit():
    import mathutils.bvhtree
    dg=bpy.context.evaluated_depsgraph_get()
    outputs=[];ts=0
    for obj in sorted(scene.objects,key=lambda o:o.name):
        if obj.type!='MESH' or obj.name[:1]!='R':continue
        evaluated=obj.evaluated_get(dg)
        m=evaluated.to_mesh(); m.calc_loop_triangles()
        bm=bmesh.new();bm.from_mesh(m)
        bad=sum(1 for edge in bm.edges if not edge.is_manifold)
        normal_bad=sum(1 for edge in bm.edges if not edge.is_contiguous)
        zero=sum(1 for f in bm.faces if f.calc_area()<1e-13)
        bv=mathutils.bvhtree.BVHTree.FromBMesh(bm)
        inter=set()
        bm.faces.ensure_lookup_table()
        for i,j in bv.overlap(bv):
            if i>=j: continue
            if not set(bm.faces[i].verts).intersection(bm.faces[j].verts):inter.add((i,j))
        volume=bm.calc_volume(signed=True)
        num=len(m.loop_triangles);ts+=num
        coords=[(v.co[0]*500+400,1000-v.co[2]*500,v.co[1]*500+400) for v in m.vertices]
        bounds=[round(fn(axis),3) for axis in zip(*coords) for fn in (min,max)]
        outputs.append([obj.name,obj['surface'],len(m.vertices),num,bad,normal_bad,zero,len(inter),round(volume,11),*bounds])
        bm.free();evaluated.to_mesh_clear()
    print('AUDIT',ts,len(outputs),'problems',[(x[0],x[4:9]) for x in outputs if any(x[4:8]) or x[8]<=0])
    with (log/'网格检查.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows([['物件','材质','顶点','三角形','非流形边','绕序错误','极小面','自交面候选对','有向体积BU3','Xmin','Xmax','Ymin','Ymax','Zmin','Zmax']]+outputs)

def finish_surfaces():
    # Studio-only relief and roughness. The portable GLB retains constant PBR values.
    for key,ma in slots.items():
        if key in ['groove','iris','eye','studio']:continue
        t=ma.node_tree
        node=t.nodes.get('Principled BSDF')
        uv=t.nodes.get('Texture Coordinate')
        if not uv:continue
        noise=t.nodes.new('ShaderNodeTexNoise');noise.location=(-670,-460)
        noise.inputs['Scale'].default_value=35 if ma.metallic>.5 else 29
        noise.inputs['Detail'].default_value=5.2
        t.links.new(uv.outputs['Object'],noise.inputs['Vector'])
        ramp=t.nodes.new('ShaderNodeMapRange');ramp.location=(-295,-475)
        val=ma.roughness
        ramp.inputs['To Min'].default_value=val-.175
        ramp.inputs['To Max'].default_value=val+.18
        t.links.new(noise.outputs['Fac'],ramp.inputs['Value'])
        t.links.new(ramp.outputs[0],node.inputs['Roughness'])

def studio():
    global cam,ground,rig
    rig=bpy.data.collections.new('Studio · excluded from GLB')
    scene.collection.children.link(rig)
    def link(ob):
        rig.objects.link(ob)
        return ob
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=2
    scene.cycles.use_denoising=True
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.05
    scene.render.image_settings.file_format='PNG'
    scene.render.resolution_percentage=100
    scene.render.film_transparent=False
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.45
    worldscene=bpy.data.worlds.new('Cool ambient')
    scene.world=worldscene;worldscene.use_nodes=True
    bg=worldscene.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.32,.42,.51,1);bg.inputs[1].default_value=.48
    def area(name,loc,target,size,watts,color,shape=1):
        lamp=bpy.data.lights.new(name,'AREA');lamp.energy=watts;lamp.color=color
        lamp.shape='RECTANGLE';lamp.size=size;lamp.size_y=size*shape
        ob=link(bpy.data.objects.new(name,lamp));ob.location=loc
        ob.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    area('Soft key',(-2.45,-2.25,3.85),(0,0,1.17),2,307,(1,.869,.705),1.44)
    area('Pearl fill',(2.4,-1.6,2.25),(0,0,1.3),1.72,98,(.718,.87,1),1.69)
    area('Rim',(1.14,1.96,3.15),(0,0,1.2),1.13,244,(1,.82,.63),1.7)
    area('West strip',(-1.63,.7,2),(0,0,1.55),.48,47,(.695,.83,1),3.5)
    gm=bpy.data.meshes.new('Ground')
    gm.from_pydata([(-90,-90,-.001),(90,-90,-.001),(90,90,-.001),(-90,90,-.001)],[],[(0,1,2,3)])
    gm.materials.append(material('studio'));ground=link(bpy.data.objects.new('Ground',gm))
    cam=link(bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens')))
    scene.camera=cam
    for ob in rig.objects:ob.hide_select=True
    rig.hide_viewport=True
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
def editview():
    for sc in bpy.data.screens:
        for area in sc.areas:
            if area.type!='VIEW_3D':continue
            sp=area.spaces.active
            sp.region_3d.view_location=(0,0,1)
            sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
            sp.region_3d.view_distance=3.38
            sp.region_3d.view_perspective='ORTHO'
            sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
            sp.overlay.show_overlays=False
def save(file):
    editview()
    bpy.ops.wm.save_as_mainfile(filepath=str(root/file),compress=True)
def make():
    if 'block' in args:
        start(True);studio();shot(-26,9);save('整体初模.blend')
        shot(-26,9,file='初模',res=(560,640),samples=5)
        return
    start()
    if 'audit' in args:audit()
    if 'export' in args:
        export();export(True);variant(False)
    finish_surfaces()
    studio()
    if 'save' in args:
        shot(-29,15,(0,0,.948),2.49,(1400,1680),36,floor=True,persp=True)
        save('羊首完整单体.blend')
    if 'test' in args:
        shot(-30,10,(0,-.036,1.676),.94,(780,690),8,'试看头部')
        shot(-31,15,(0,0,.955),2.5,(630,760),7,'试看整体',True,True)
        shot(0,0,file='试看正面')
    if 'full' in args:
        shot(-30,15,(0,0,.955),2.50,(1280,1536),28,'主案',True,True)
        shot(-26,10,(0,-.038,1.676),.973,(1450,1190),32,'铜首',False)
        variant(True);shot(-30,15,(0,0,.955),2.50,(1280,1536),20,'铜身对照',True,True)
        variant(False)
    if 'ortho' in args:
        for name,angle,v in [('正面',0,0),('背面',180,0),('左侧',90,0),('右侧',-90,0),('俯视',0,90),('仰视',0,-90),('斜视',-46,12)]:
            planar=abs(v)==90
            shot(angle,v,(0,0,1) if not planar else (0,0,.9),1.6 if planar else (2.38 if name=='斜视' else 2.075),(720,576) if planar else (720,900),10,name)
if __name__=='__main__':make()

