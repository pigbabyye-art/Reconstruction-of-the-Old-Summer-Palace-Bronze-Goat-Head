"""Pack KHR-independent glTF 2.0 with the original index order and embedded PNGs."""
from mesh_io import *
import hashlib
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(variant):
    j,b=read(old/'未羊坐像_A.glb')
    j.update(asset=dict(version='2.0',generator='R2.3 | UV and object-space material baker'),accessors=[],bufferViews=[],textures=[],images=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)])
    j['scenes'][0]['extras'].update(model='R2.3',variant=variant,geometry='R2.2',material='Analogy only. Horse head and garden marble samples. No direct testing of this sheep or individual plinth.')
    data=bytearray()
    def view(raw,target=None):
        data.extend(b'\0'*(-len(data)%4))
        d=dict(buffer=0,byteOffset=len(data),byteLength=len(raw))
        if target:d.update(target=target)
        j['bufferViews'].append(d);data.extend(raw)
        return len(j['bufferViews'])-1
    def new(a,typ,pos=False):
        s=typ=='SCALAR'
        k=5123 if s and a.max()<65535 else 5125 if s else 5126
        raw=a.astype({5123:'<u2',5125:'<u4',5126:'<f4'}[k]).tobytes()
        d=dict(type=typ,bufferView=view(raw,34963 if s else 34962),componentType=k,count=a.size if s else len(a))
        if pos:d.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        j['accessors'].append(d)
        return len(j['accessors'])-1
    for o,(n,g,mid,P,N,I) in zip(j['nodes'],source()):
        assert o['name']==n
        o['extras']['revision']='R2.3'
        p=j['meshes'][o['mesh']]['primitives'][0]
        d=get(n);pi=d['idx'];tri=d['tri'];t=d['tan'][:,[0,2,1,3]].copy();t[:,2:]*=-1
        uv=d['uv'].copy();uv[:,1]=1-uv[:,1]
        p['attributes']=dict(POSITION=new(P[pi],'VEC3',True),NORMAL=new(N[pi],'VEC3'),TEXCOORD_0=new(uv,'VEC2'),TANGENT=new(t,'VEC4'))
        p['indices']=new(tri,'SCALAR')
    for fam in ['Head','Robe' if variant=='A' else 'RobeCu','Plinth']:
        for suf in ['BaseColor','ORM','Normal']:
            name=fam+'_'+suf
            raw=(out/'textures'/(name+'.png')).read_bytes()
            j['textures'].append(dict(sampler=0,source=len(j['images'])))
            j['images'].append(dict(bufferView=view(raw),name=name,mimeType='image/png'))
    for k,mat in enumerate(j['materials']):
        a=0 if k<=6 else 3 if k<=8 else 6
        name=mat['name'] if variant=='A' or k!=7 else 'robe_copper'
        mat.update(name=name,pbrMetallicRoughness=dict(baseColorTexture={'index':a},baseColorFactor=[1,1,1,1],metallicRoughnessTexture={'index':a+1},roughnessFactor=1,metallicFactor=1),
            occlusionTexture=dict(index=a+1,strength=.75),normalTexture=dict(index=a+2,scale=1))
    data.extend(b'\0'*(-len(data)%4))
    j['buffers']=[dict(byteLength=len(data))]
    body=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode()
    body+=b' '*(-len(body)%4)
    path=out/('未羊坐像_'+variant+'.glb')
    with path.open('wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(body)+len(data),len(body),b'JSON'));f.write(body)
        f.write(struct.pack('<I4s',len(data),b'BIN\x00'));f.write(data)
    print(path,sha(path))
if __name__=='__main__':
    for variant in 'AB':write(variant)
