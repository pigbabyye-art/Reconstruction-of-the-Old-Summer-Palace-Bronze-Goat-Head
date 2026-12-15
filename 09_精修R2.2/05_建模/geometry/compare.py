"""Compare two exported GLBs object by object and hash the actual browser payload."""
from pathlib import Path
import csv,base64,hashlib,json,struct
root=Path(__file__).resolve().parents[1]; baseline=root.parent/'04_复核/R2.1'; web=root.parent/'06_网页'
def sha(buf):return hashlib.sha256(buf).hexdigest()
def geom(path):
    buf=path.read_bytes()
    n=struct.unpack_from('<I',buf,12)[0];d=json.loads(buf[20:20+n])
    def array(i):
        a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
        assert v.get('byteStride',0)==0
        start=28+n+v.get('byteOffset',0)+a.get('byteOffset',0)
        length=a['count']*{'SCALAR':1,'VEC3':3}[a['type']]*{5121:1,5123:2,5125:4,5126:4}[a['componentType']]
        return buf[start:start+length]
    nodes={}
    for node in d['nodes']:
        assert not set(node)&{'translation','rotation','matrix','scale'}
        p=d['meshes'][node['mesh']]['primitives'][0]
        attrs=p['attributes']
        nodes[node['name']]=sha(array(attrs['POSITION'])+array(attrs['NORMAL'])+array(p['indices']))
    return nodes,d
a,_=geom(baseline/'未羊坐像_A.glb');b,doc=geom(root/'未羊坐像_A.glb')
same=sorted(k for k in b if b[k]==a.get(k))
# The approved horns, neck, collar, robe, low hand and plinth must stay fixed.
fixed=('R02','R05','R06','R07_R','R09','R10','R11','R12')
assert all(k in same for k in set(a)|set(b) if k.startswith(fixed))
assert all(any(k not in same for k in b if k.startswith(key)) for key in ('R03','R04','R08'))
for f in ['未羊坐像_A.glb','主案.png']:
    p=root/f if f.endswith('.glb') else root/'渲染'/f
    assert p.read_bytes()==(web/'assets'/f).read_bytes()
payload=(web.parent/'07_交付/未羊坐像_离线演示.html').read_text()
assert base64.b64decode(payload.split('window.YANG="')[1].split('"')[0])==(root/'未羊坐像_A.glb').read_bytes()
with (root/'复核/前后几何.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['网格','精修前坐标法线索引 SHA256','精修后坐标法线索引 SHA256','对比'])
    for k in sorted(set(a)|set(b)):
        label='相同' if k in same else '本版加入' if k not in a else '本版移除' if k not in b else '改变'
        w.writerow([k,a.get(k,''),b.get(k,''),label])
(root/'textures/PBR参数.json').write_text(json.dumps({m['name']:m['pbrMetallicRoughness'] for m in doc['materials']},indent=2))
print('identical meshes',same)
print('verified: static assets and offline viewer')
