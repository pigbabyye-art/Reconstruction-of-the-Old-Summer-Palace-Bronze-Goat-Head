"""Audit hand contacts on the final saved surface. Signed local distances, not historical dimensions."""
import bpy,bmesh,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'geometry'))
from geometry import world
bpy.ops.wm.open_mainfile(filepath=str(base/'羊首完整单体.blend'),load_ui=False)
deps=bpy.context.evaluated_depsgraph_get()
def mesh(n):
    m=bmesh.new();m.from_object(bpy.data.objects[n],deps);return m
items={}
for part,target,seeds in [
    ('R07_R_palm_fingers','R09_seated_drapery',[(458,583,225),(453,600,218),(443,613,212),(428,623,209)]),
    ('R07_L_palm_fingers','R08_unidentified_held_object',[None]),
    ('R07_L_thumb','R08_unidentified_held_object',[None])]:
    obj=mesh(part);peer=mesh(target)
    b=BVHTree.FromBMesh(peer)
    tests=[]
    for seed in seeds:
        dists=[]
        for v in obj.verts:
            if seed is not None and (v.co-Vector(world(seed))).length>.024:continue
            q,n,f,d=b.find_nearest(v.co)
            dists.append(500*d*(1 if (v.co-q).dot(n)>0 else -1))
        tests.append(dict(seed=seed,lowest=round(min(dists),4),highest=round(max(dists),4),count=len(dists)))
    items[part]=dict(target=target,checks=tests)
    obj.free();peer.free()
print(items)
(base/'复核/掌指接触.json').write_text(json.dumps(items,indent=2))

