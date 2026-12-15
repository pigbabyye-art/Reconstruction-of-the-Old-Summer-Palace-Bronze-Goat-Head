"""将本地 GLB 和同批角线控制点封装为静态脚本，供浏览器直接从磁盘加载。"""
import json
import sys
import base64
import hashlib
import struct
from pathlib import Path

out = Path(__file__).resolve().parent
source = out.parent / '05_建模'
path = Path(sys.argv[1]) if len(sys.argv) > 1 else source / '未羊坐像_A.glb'
data = path.read_bytes()
assert struct.unpack('<4s2I', data[:12]) == (b'glTF', 2, len(data))
document = json.loads(data[20:20 + struct.unpack_from('<I', data, 12)[0]])
assert not any(item.get('uri') for item in document.get('buffers', []))
controls = source / 'process' / 'horns.json'
points = json.loads(controls.read_text(encoding='utf-8-sig'))
assert len(points['horns']) == 2
for horn in points['horns']:
    assert len(horn['controls']) == 4 and len(horn['rings']) == horn['sections'] + 1
    assert all(len(ring) == horn['sides'] for ring in horn['rings'])
    assert any(mesh['name'] == horn['name'] for mesh in document['meshes'])
digest = hashlib.sha256(data).hexdigest()
header = '/* A · SHA-256 ' + digest + ' */\nwindow.HORNS=' + json.dumps(points,ensure_ascii=False) + ';\nwindow.YANG="'
result = out / 'model.js'
result.write_bytes(header.encode('utf-8') + base64.b64encode(data) + b'";\n')
print('GLB', len(data), 'bytes /',len(document['meshes']),'meshes /', digest)
print(result, 'control data included' if points else 'no separate control data')


(out/'assets').mkdir(exist_ok=True)
(out/'assets'/path.name).write_bytes(data)

# Single-file demo for offline review and machines without a local server.
poster=source/'渲染'/'主案.png'
if poster.exists():(out/'assets'/'主案.png').write_bytes(poster.read_bytes())
else:poster=out/'assets'/'主案.png'
shell=(out/'index.html').read_text()
sheet=(out/'style.css').read_text().replace('assets/主案.png','data:image/png;base64,'+base64.b64encode(poster.read_bytes()).decode('ascii'))
shell=shell.replace('<link rel="stylesheet" href="style.css">','<style>'+sheet+'</style>')
for file in ('model.js','geometry.js','engine.js','viewer.js'):
    code=(out/file).read_text()
    assert '</script>' not in code
    shell=shell.replace('<script src="'+file+'"></script>','<script>'+code+'</script>')
dest=out.parent/'07_交付'
dest.mkdir(exist_ok=True)
(dest/'未羊坐像_离线演示.html').write_text(shell)

