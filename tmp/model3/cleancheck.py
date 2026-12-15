import sys,runpy
from pathlib import Path
root=Path('tmp/model3/clean')
script=root/'05_建模/geometry/build.py'
sys.argv=['blender','--','export','save','audit']
runpy.run_path(str(script),run_name='__main__')
import bpy
print('end build',bpy.app.version_string)

