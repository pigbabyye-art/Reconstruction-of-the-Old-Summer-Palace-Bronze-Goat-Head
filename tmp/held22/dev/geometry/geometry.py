"""R2.0 design coordinates (front X, top-down Y, depth Z). Blender is Z-up."""
import bpy,bmesh,math
from mathutils import Vector
from math import cos,sin,pi
from collections import defaultdict
from pathlib import Path

root=Path(__file__).resolve().parents[1]
groups={}
parts=['','Face','Horns','Ears','Muzzle','Neck','Robe','SleevesHands','Attribute','Drapery','Top','Cove','Foot']
slots={}
def world(p):
    x,y,z=p
    return ((x-400)*.002,(z-400)*.002,(1000-y)*.002)
def material(key):
    if key in slots:return slots[key]
    # Linear RGB, metallic, perceptual roughness. Display values only.
    props={
        'copper':((.31,.113,.047),.81,.415),'crest':((.391,.159,.063),.82,.39),
        'horn':((.302,.117,.041),.78,.4),'shade':((.188,.067,.025),.72,.45),
        'groove':((.032,.012,.006),.61,.49),'eye':((.130,.052,.020),.77,.377),
        'iris':((.022,.009,.005),.80,.473),'stone':((.452,.484,.443),.008,.59),
        'fold':((.345,.366,.314),.004,.63),'base':((.418,.452,.41),.005,.60),
        'edge':((.461,.496,.461),.01,.53),'object':((.54,.433,.287),.075,.46),
        'studio':((.016,.027,.030),.01,.81),
    }
    rgb,metal,rough=props.get(key,props['stone'])
    ma=bpy.data.materials.new(key)
    ma.diffuse_color=(*rgb,1);ma.roughness=rough;ma.metallic=metal
    ma.use_nodes=True
    tree=ma.node_tree
    nt=tree.nodes;link=tree.links.new
    b=nt.get('Principled BSDF')
    for k,v in [('Base Color',(*rgb,1)),('Roughness',rough),('Metallic',metal)]:b.inputs[k].default_value=v
    if key not in ['eye','iris','groove','studio']:
        tc=nt.new('ShaderNodeTexCoord');tc.location=(-940,-140)
        noise=nt.new('ShaderNodeTexNoise');noise.location=(-620,-140)
        noise.inputs['Scale'].default_value=260 if metal>.5 else 180
        noise.inputs['Detail'].default_value=3.5
        link(tc.outputs['Object'],noise.inputs['Vector'])
        bump=nt.new('ShaderNodeBump');bump.location=(-320,-110)
        bump.inputs['Strength'].default_value=.145 if metal>.5 else .205
        bump.inputs['Distance'].default_value=.0007 if metal>.5 else .0013
        link(noise.outputs['Fac'],bump.inputs['Height']);link(bump.outputs['Normal'],b.inputs['Normal'])
    slots[key]=ma
    return ma

def mesh(name,verts,faces,mat='stone',sub=0):
    data=bpy.data.meshes.new(name)
    data.from_pydata([world(v) for v in verts],[],[tuple(f) for f in faces])
    data.validate(verbose=False)
    bm=bmesh.new();bm.from_mesh(data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0000001)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(data);bm.free();data.update()
    data.polygons.foreach_set('use_smooth',[True]*len(data.polygons))
    ob=bpy.data.objects.new(name,data)
    key=name[:3]
    if key not in groups:
        co=bpy.data.collections.new(key+'_'+parts[int(key[1:])])
        bpy.context.scene.collection.children.link(co);groups[key]=co
    groups[key].objects.link(ob)
    ob.data.materials.append(material(mat))
    ob['part']=key;ob['surface']=mat;ob['source']='R2.0';ob['revision']='R2.1'
    if sub:
        mod=ob.modifiers.new(name='Surface',type='SUBSURF')
        mod.levels=sub;mod.render_levels=sub
    return ob

def grid(name,rings,mat,sub=0,cap=True):
    n=len(rings[0]);m=len(rings)
    fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n)]
    if cap:fs.extend([tuple(range(n))[::-1],tuple(range(n*(m-1),n*m))])
    return mesh(name,[v for ring in rings for v in ring],fs,mat,sub)

def axes(t,normal=None):
    d=t.normalized()
    if normal is None or abs(normal.dot(d))>.999:
        normal=min([Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))],key=lambda x:abs(x.dot(d)))
    n=(normal-d*normal.dot(d)).normalized()
    return n,d.cross(n).normalized()
def tube(name,points,radii,mat='stone',sides=12,sub=1):
    pp=[Vector(p) for p in points];n=None;rings=[]
    for k,p in enumerate(pp):
        t=pp[min(k+1,len(pp)-1)]-pp[max(0,k-1)]
        n,b=axes(t,n)
        r=radii[k] if hasattr(radii,'__iter__') else radii
        r,s=r if hasattr(r,'__iter__') else (r,r)
        rings.append([p+n*(max(.015,r)*cos(2*pi*i/sides))+b*(max(.015,s)*sin(2*pi*i/sides)) for i in range(sides)])
    return grid(name,rings,mat,sub)
def sample(rows,n=4):
    """Uniform cubic Hermite, interpolating the hand-set profile controls."""
    out=[]
    for i in range(len(rows)-1):
        a,b,c,d=[rows[max(0,min(len(rows)-1,k))] for k in (i-1,i,i+1,i+2)]
        for j in range(n):
            t=j/n
            out.append(tuple(v1+.5*t*(v2-v0+t*(2*v0-5*v1+4*v2-v3+t*(3*(v1-v2)+v3-v0))) for v0,v1,v2,v3 in zip(a,b,c,d)))
    return out+[rows[-1]]
