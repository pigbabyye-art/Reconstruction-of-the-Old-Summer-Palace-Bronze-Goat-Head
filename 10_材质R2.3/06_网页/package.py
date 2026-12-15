"""封装可直接在本机浏览器打开的双方案 GLB 演示文件，仅使用 Python 标准库。"""
import argparse
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / '05_建模'
REFERENCE = ROOT / 'R2.2材质.json'


def load(path):
    data = path.read_bytes()
    if struct.unpack_from('<4s2I',data) != (b'glTF', 2, len(data)):
        raise ValueError(f'GLB 文件头异常 {path}')
    length = struct.unpack_from('<I',data,12)[0]
    doc = json.loads(data[20:20+length])
    assert len(doc['buffers']) == 1 and 'uri' not in doc['buffers'][0]
    bin_data = memoryview(data)[28+length:]
    def span(view):
        record = doc['bufferViews'][view]
        offset = record.get('byteOffset',0)
        return bin_data[offset:offset+record['byteLength']]
    parts = {}
    for node in doc['nodes']:
        if 'mesh' not in node: continue
        name = node['name']
        prim, = doc['meshes'][node['mesh']]['primitives']
        # Reuse A's vertex arrays for B only when every index and attribute matches.
        geo = {}
        for key,i in {**prim['attributes'],'indices':prim['indices']}.items():
            acc = doc['accessors'][i]
            geo[key] = (acc.get('byteOffset',0),acc['componentType'],acc['count'],acc['type'],
                        sha256(span(acc['bufferView'])).hexdigest())
        assert name not in parts
        parts[name] = (geo,prim['material'])
    images = [(im['mimeType'],span(im['bufferView'])) for im in doc.get('images',[])]
    return data,doc,parts,images


def reference(folder):
    # Preserve both historical factor sets as compact local JSON for standalone rebuilds.
    versions = {}
    for side in 'AB':
        data, doc, parts, _ = load(folder / f'未羊坐像_{side}.glb')
        versions[side] = {'sha256':sha256(data).hexdigest(),'mesh':{n:i for n,(_,i) in parts.items()},
                          'materials':doc['materials']}
    REFERENCE.write_text(json.dumps(versions,ensure_ascii=False,indent=2)+'\n')


def build(path,other,dest):
    data,doc,parts,images = load(path)
    second,doc_b,parts_b,images_b = load(other)
    assert all(p.keys() >= {'POSITION','NORMAL','TEXCOORD_0','TANGENT'} for p,_ in parts.values())
    assert images and images_b and all(t=='image/png' for t,v in images+images_b)
    assert {n:v for n,(v,m) in parts.items()} == {n:v for n,(v,m) in parts_b.items()},'两案几何不一致'
    original = json.loads(REFERENCE.read_text())
    assert all(set(v['mesh']) == set(parts) for v in original.values()),'部件名称和 R2.2 不符'
    points = json.loads((SOURCE/'process'/'horns.json').read_text(encoding='utf-8-sig'))
    assert len(points['horns']) == 2
    for horn in points['horns']:
        assert len(horn['controls'])==4 and len(horn['rings'])==horn['sections']+1
        assert all(len(ring)==horn['sides'] for ring in horn['rings'])
        assert horn['name'] in parts or any(m['name']==horn['name'] for m in doc['meshes'])
    # Map B to the same image bank. Only isolated new textures enter the script.
    image_ids = {sha256(v).digest():i for i,(_,v) in enumerate(images)}
    new_images, remap = [], []
    for mime,v in images_b:
        key = sha256(v).digest()
        if key not in image_ids:
            image_ids[key] = len(images)+len(new_images)
            new_images.append({'type':mime,'data':b64encode(v).decode('ascii')})
        remap.append(image_ids[key])
    alternate = {'mesh':{n:i for n,(_,i) in parts_b.items()},'materials':doc_b['materials'],
                 'textures':[{**t,'source':remap[t['source']]} for t in doc_b.get('textures',[])],
                 'images':new_images}
    key, key_b = sha256(data).hexdigest(), sha256(second).hexdigest()
    poster = SOURCE/'渲染'/'主案.png'
    if not poster.exists(): raise FileNotFoundError(f'请先渲染 {poster}')
    result = ROOT/'model.js'
    with result.open('w',encoding='utf8') as f:
        f.write(f'/* A · SHA-256 {key} */\n/* B · SHA-256 {key_b} */\n')
        for name,item in [('HORNS',points),('ORIGINAL',original),('ALTERNATE',alternate)]:
            f.write('window.'+name+'='+json.dumps(item,ensure_ascii=False,separators=(',',':'))+';\n')
        f.write('window.YANG="'+b64encode(data).decode('ascii')+'";\n')
    print(f'{len(parts)} meshes, {len(images)} A images, {len(new_images)} additional B images')
    print('A',key,'B',key_b)
    assets = ROOT/'assets'
    assets.mkdir(exist_ok=True)
    (assets/'未羊坐像_A.glb').write_bytes(data)
    (assets/'主案.png').write_bytes(poster.read_bytes())
    shell = (ROOT/'index.html').read_text()
    sheet = (ROOT/'style.css').read_text().replace('assets/主案.png','data:image/png;base64,'+b64encode(poster.read_bytes()).decode('ascii'))
    shell = shell.replace('<link rel="stylesheet" href="style.css">','<style>'+sheet+'</style>')
    for file in ('model.js','geometry.js','engine.js','viewer.js'):
        code = (ROOT/file).read_text()
        assert '</script>' not in code
        shell = shell.replace('<script src="'+file+'"></script>','<script>'+code+'</script>')
    dest.mkdir(exist_ok=True,parents=True)
    output = dest/'未羊坐像_离线演示.html'
    output.write_text(shell)
    print(output,output.stat().st_size,'bytes')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('main',nargs='?',type=Path,default=SOURCE/'未羊坐像_A.glb')
    cli.add_argument('--other',type=Path,default=SOURCE/'未羊坐像_B.glb')
    cli.add_argument('--dest',type=Path,default=ROOT.parent/'07_交付')
    cli.add_argument('--reference',type=Path,help='仅在需重取 R2.2 素色材质时指向旧版 05_建模 目录')
    args = cli.parse_args()
    if args.reference: reference(args.reference)
    else: build(args.main,args.other,args.dest)
