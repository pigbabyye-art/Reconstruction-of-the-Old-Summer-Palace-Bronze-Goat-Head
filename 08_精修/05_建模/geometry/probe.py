import sys,bpy
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'geometry'))
import horns
bpy.ops.wm.read_factory_settings(use_empty=True)
h=horns.build()
print('probe',[(g['name'],len(g['vertices']),len(g['triangles']),g['sha256']) for g in h])
bpy.ops.export_scene.gltf(filepath=str(D/'process'/'R02.glb'),export_format='GLB',export_yup=True,export_apply=True,export_extras=True)

