import bpy
from pathlib import Path
p=Path('05_建模').resolve()
bpy.ops.wm.open_mainfile(filepath=str(p/'羊首完整单体.blend'),load_ui=False)
s=bpy.context.scene
print('scene', s['variant'],len(bpy.data.collections),s.render.engine)
objs=[o for o in s.objects if o.type=='MESH' and o.name.startswith('R')]
assert len(objs)==70 and {o['part'] for o in objs}=={'R%02d'%i for i in range(1,13)}
assert all(o.data.materials[0].name=='stone' for o in objs if o['part'] in ['R06','R07','R09'])
assert all(im.source=='GENERATED' or im.packed_file or im.type in ['RENDER_RESULT','COMPOSITING'] for im in bpy.data.images)
assert s.camera is not None
print('Verified geometry, materials, camera, no missing external textures.')
