"""Put R2.2's indexed surface and R2.3 PBR atlases into its original light rig."""
import bpy,sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh_io import *
from mathutils import Vector
from math import radians
bpy.ops.wm.open_mainfile(filepath=str(old/'羊首完整单体.blend'),load_ui=False)
scene=bpy.context.scene;cam=scene.camera;ground=bpy.data.objects['Ground']
scene['model']='R2.3';scene['geometry']='R2.2';scene['surface_note']='Historical analogy, no direct analysis of sheep or plinth'
scene.cycles.seed=115;scene.cycles.use_animated_seed=False
bpy.context.preferences.filepaths.save_version=0
for n,g,m,P,N,I in source():
    o=bpy.data.objects[n]
    assert np.allclose(o.matrix_world,np.eye(4))
    o.modifiers.clear()
    mesh=bpy.data.meshes.new(n+' | UV')
    mesh.from_pydata(xyz(P).tolist(),[],I.tolist());mesh.update()
    o.data=mesh
    d=get(n)
    layer=mesh.uv_layers.new(name='UVMap')
    layer.data.foreach_set('uv',d['uv'][d['tri']].ravel())
    mesh.polygons.foreach_set('use_smooth',np.ones(len(I),dtype=bool))
    mesh.normals_split_custom_set_from_vertices(xyz(N).tolist())
    o['revision']='R2.3'
    mesh.update()
bpy.data.orphans_purge(do_recursive=True)
def surface(fam):
    mat=bpy.data.materials.new('R2.3 • '+fam);mat.use_nodes=True
    mat.diffuse_color=(.26,.098,.066,1) if fam in ['Head','RobeCu'] else (.62,.60,.56,1)
    graph=mat.node_tree;nodes=graph.nodes;nodes.clear()
    def node(kind,x,y,label=''):
        nd=nodes.new('ShaderNode'+kind);nd.location=(x,y);nd.label=label;return nd
    link=graph.links.new
    outnode=node('OutputMaterial',510,240);shader=node('BsdfPrincipled',110,240,'历史材质推定')
    link(shader.outputs[0],outnode.inputs['Surface'])
    tc=node('TexCoord',-1080,80)
    def tex(cls,y,label):
        tex=node('TexImage',-795,y,label)
        im=bpy.data.images.load(str(out/'textures'/(fam+'_'+cls+'.png')),check_existing=True)
        im.colorspace_settings.name='sRGB' if cls=='BaseColor' else 'Non-Color'
        im.pack();im.filepath='//textures/'+fam+'_'+cls+'.png'
        tex.image=im;tex.extension='EXTEND';tex.width=290
        link(tc.outputs['UV'],tex.inputs[0]);return tex.outputs['Color']
    link(tex('BaseColor',480,'基色 · sRGB'),shader.inputs['Base Color'])
    split=node('SeparateColor',-359,45,'R 遮蔽供实时端使用 · G 粗糙度 · B 金属度')
    link(tex('ORM',95,'遮蔽 / 粗糙度 / 金属度'),split.inputs[0])
    link(split.outputs[1],shader.inputs['Roughness']);link(split.outputs[2],shader.inputs['Metallic'])
    bump=node('NormalMap',-357,-220,'切线空间 · +Y');bump.uv_map='UVMap'
    link(tex('Normal',-290,'法线 · Non-Color'),bump.inputs['Color']);link(bump.outputs[0],shader.inputs['Normal'])
    return mat
mats={k:surface(k) for k in ['Head','Robe','Plinth','RobeCu']}
mats['RobeCu'].use_fake_user=True
def switch(alt):
    for o in scene.objects:
        if o.name[0]!='R' or o.type!='MESH':continue
        g=int(o.name[1:3]);fam='Head' if g<6 else 'Plinth' if g>=10 else 'RobeCu' if alt and g!=8 else 'Robe'
        o.data.materials.clear();o.data.materials.append(mats[fam])
    scene['variant']='B' if alt else 'A'
switch(False)
def shot(az,elev,focus,scale,res,samples,file,floor):
    a,e=radians(az),radians(elev);d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.location=Vector(focus)+d*6.5;cam.rotation_euler=(math.pi*.5-e,0,a)
    cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.data.lens=36*6.5/scale
    scene.render.resolution_x,scene.render.resolution_y=res;scene.cycles.samples=samples;ground.hide_render=not floor
    if file:
        scene.render.filepath=str(file);bpy.ops.render.render(write_still=True)
shot(-36,9,(0,0,.97),2.40,(1240,1460),36,None,True)
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.region_3d.view_location=(0,0,1)
            sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
            sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.shading.show_cavity=True;sp.overlay.show_overlays=False
for m in mats.values():
    m.node_tree.nodes.active=next(k for k in m.node_tree.nodes if k.type=='TEX_IMAGE' and 'BaseColor' in k.image.name)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'羊首完整单体.blend'),compress=True)
args=sys.argv[sys.argv.index('--')+1:]
if 'proof' in args:
    shot(-49.35,10.26,(0,-.024,1.686),.908,(1160,1050),20,cache/'head.png',False)
    shot(-30,11,(0,0,.212),1.90,(1350,615),18,cache/'stone.png',True)
    shot(-49.35,10.26,(0,0,.972),2.42,(1040,1190),18,cache/'whole.png',True)
if 'hero' in args:
    shot(-36,9,(0,0,.97),2.40,(1240,1460),38,out/'渲染/主案.png',True)
    switch(True);shot(-36,9,(0,0,.97),2.40,(1240,1460),38,out/'渲染/铜身对照.png',True)
