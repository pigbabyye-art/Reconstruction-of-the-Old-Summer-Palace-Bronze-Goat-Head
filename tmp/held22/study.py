import bpy,bmesh,sys,pathlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
here=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(here/'dev/geometry'))
import build as b
import geometry,arms
args=sys.argv[sys.argv.index('--')+1:]
targ=args[0]
b.start()
def asmesh(ob):
    d=bpy.context.evaluated_depsgraph_get()
    bm=bmesh.new();bm.from_object(ob,d)
    return bm
t={}
for ob in bpy.context.scene.objects:
    if ob.name[:3] not in ['R06','R07','R09']:continue
    bm=asmesh(ob)
    t[ob.name]=BVHTree.FromBMesh(bm)
    bm.free()
tests=[([160, 348, 237], [463, 472, 238]), ([160, 346, 235], [463, 472, 238]), ([160, 346, 235], [462, 472, 238]), ([162, 347, 238], [462, 471, 238]), ([156, 346, 232], [463, 472, 238]), ([152, 345, 228], [462, 472, 238]), ([162, 348, 238], [464, 473, 239])]
for i,(g,h) in enumerate(tests if targ=='batch' else [(None,None)]):
    name='R08_unidentified_held_object'
    if g:
        ob=bpy.data.objects[name]
        bpy.data.objects.remove(ob,do_unlink=True)
        func=(here/'dev/geometry/arms.py').read_text().split('def held_object():')[1].split('def build')[0]
        func='def trial():'+func.replace('start=(198,357,184); end=(484,483,244)',f'start={tuple(g)}; end={tuple(h)}')
        exec(func+'\ntrial()',arms.__dict__)
        bpy.context.view_layer.update()
    bm=asmesh(bpy.data.objects[name]); mesh=BVHTree.FromBMesh(bm)
    print('try',i,g,h)
    for k,v in t.items():
        if k.startswith('R07_L') and ('palm' in k or 'thumb' in k):
            bt=asmesh(bpy.data.objects[k]);pts=[x.co for x in bt.verts];tree=mesh
        elif k.startswith('R07_R') and ('palm' in k or 'thumb' in k):continue
        else:
            pts=[x.co for x in bm.verts];tree=v
        vals=[]
        for wp in pts:
            q,n,fi,d=tree.find_nearest(wp)
            vals.append((d*500*(1 if (wp-q).dot(n)>0 else -1),wp))
        val,wp=min(vals,key=lambda p:p[0])
        if val<35 or ('palm' in k or 'thumb' in k):print('at',k,round(val,3),'at point',*[round(x,1) for x in [400+wp.x*500,1000-wp.z*500,400+wp.y*500]],'faces',len(v.overlap(mesh)))
    bm.free()
if targ!='batch':
    b.audit();b.export();b.finish_surfaces();b.studio();b.out=here
    for a,t,f,sc,res,label in [
        (-49.35,10.26,(0,-.163,1.132),1.182,(900,648),'oblique'),
        (-12,14,(0,-.243,1.066),1.135,(900,680),'hand'),
        (21,53,(0,-.240,1.107),1.21,(900,687),'top2'),
        (0,0,(0,-.23,1.116),1.25,(860,580),'front'),
        (90,0,(0,-.23,1.116),1.2,(720,570),'side'),
        (37,37,(0,-.312,1.012),1.006,(750,570),'slant'),
        (-12,14,(.13,-.33,1.06),.47,(780,600),'detail'),
        (0,85,(0,-.24,1.12),1.18,(720,480),'top')]:
        if len(args)>1 and label not in args[1:]:continue
        b.shot(a,t,f,sc,res,5,targ+'_'+label,False)