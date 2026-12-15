import struct, json, numpy as np
from pathlib import Path
out=Path(__file__).resolve().parents[1]
root=out.parent
old=root.parent/'09_精修R2.2'/'05_建模'
cache=root.parent/'tmp/r23'
cache.mkdir(exist_ok=True,parents=True)
def read(p):
    with open(p,'rb') as f:
        assert f.read(4)==b'glTF'
        f.seek(12)
        n,t=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
        n,t=struct.unpack('<II',f.read(8));b=f.read(n)
    return j,b
def attr(j,b,k):
    a=j['accessors'][k];v=j['bufferViews'][a['bufferView']]
    dt={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]
    size={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    assert 'byteStride' not in v
    return np.frombuffer(b,dt,a['count']*size,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,size)
def source():
    j,b=read(old/'未羊坐像_A.glb')
    for o in j['nodes']:
        p=j['meshes'][o['mesh']]['primitives'][0]
        pos,no=[attr(j,b,p['attributes'][k]) for k in ('POSITION','NORMAL')]
        orig=attr(j,b,p['indices']).reshape(-1,3).astype(np.int32)
        part=int(o['name'][1:3]);group=0 if part<6 else 1 if part<10 else 2
        yield o['name'],group,p['material'],pos,no,orig
def xyz(a):return np.ascontiguousarray(np.stack((a[:,0],-a[:,2],a[:,1]),axis=1))
def tup(n):return cache/(n+'.npz')
def get(n):return np.load(tup(n))
