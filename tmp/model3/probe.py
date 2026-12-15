import sys,bpy
from pathlib import Path
D=Path.cwd()/'05_模型'
sys.path.insert(0,str(D/'源码'))
import horns
bpy.ops.wm.read_factory_settings(use_empty=True)
h=horns.build()
print('probe',[(g['name'],len(g['vertices']),len(g['triangles']),g['sha256']) for g in h])
bpy.ops.export_scene.gltf(filepath=str(D/'未羊坐像_A.glb'),export_format='GLB',export_yup=True,export_apply=True,export_extras=True)

