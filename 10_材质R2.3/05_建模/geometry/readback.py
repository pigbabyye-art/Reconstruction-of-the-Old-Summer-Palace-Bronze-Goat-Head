import sys,bpy,json,hashlib
from pathlib import Path
out=Path(__file__).resolve().parents[1]
readback={}
bpy.ops.wm.open_mainfile(filepath=str(out/'羊首完整单体.blend'),load_ui=False)
def capture(name):
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('R')]
    assert len(obs)==39
    count=sum(len(o.data.polygons) for o in obs)
    assert count==449940 and all(len(o.data.uv_layers)==1 for o in obs)
    assert all(o.active_material is not None and o.active_material.use_nodes for o in obs)
    mats={o.active_material.name for o in obs};tex=set()
    for m in mats:
        ns=bpy.data.materials[m].node_tree.nodes
        pr=next(n for n in ns if n.type=='BSDF_PRINCIPLED')
        assert all(pr.inputs[k].is_linked for k in ['Normal','Base Color','Metallic','Roughness'])
        for n in ns:
            if n.type=='TEX_IMAGE':
                assert n.image and list(n.image.size)==[2048,2048]
                tex.add(n.image.name)
    assert len(tex)==9,tex
    readback[name]=dict(meshes=len(obs),triangles=count,usedImages=sorted(tex),allPBRInputsLinked=True)
capture('studio')
packed={im.name for im in bpy.data.images if im.packed_file}
assert len(packed)==12,packed
for n in packed:
    assert bytes(bpy.data.images[n].packed_file.data)==(out/'textures'/n).read_bytes()
readback['studio']['packedPngFiles']=len(packed)
for side in 'AB':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(out/f'未羊坐像_{side}.glb'))
    capture(side)
(out/'复核/Blender回读.json').write_text(json.dumps(readback,indent=2,ensure_ascii=False))
print('PASSED',list(readback))
