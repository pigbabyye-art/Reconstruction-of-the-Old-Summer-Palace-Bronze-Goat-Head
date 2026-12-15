from pack import *
from collections import Counter
import csv
reports=[]; versions={}
for variant in 'AB':
    fn=out/f'未羊坐像_{variant}.glb'
    j,buf=read(fn)
    assert fn.stat().st_size==struct.unpack_from('<I',fn.read_bytes(),8)[0]
    assert all('uri' not in x for x in j['images']+j['buffers'])
    assert len(j['images'])==9
    maps=[]
    for i in j['images']:
        v=j['bufferViews'][i['bufferView']];s=v['byteOffset'];raw=buf[s:s+v['byteLength']]
        assert raw==(out/'textures'/(i['name']+'.png')).read_bytes()
        assert raw[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',raw[16:24])==(2048,2048)
        maps.append((i['name'],hashlib.sha256(raw).hexdigest()))
    assert len(j['nodes'])==39
    triangles=0;vertex=0;total=0;geom=hashlib.sha256();mesh=hashlib.sha256();bad=0
    for o,(n,g,mid,P,N,I) in zip(j['nodes'],source()):
        assert n==o['name'] and not set(o).intersection(['translation','scale','rotation','matrix'])
        prim=j['meshes'][o['mesh']]['primitives'][0];mat=j['materials'][prim['material']]
        assert mat['normalTexture']['index']==3*g+2 and mat['occlusionTexture']['index']==3*g+1
        assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==3*g
        assert mat['pbrMetallicRoughness']['metallicRoughnessTexture']['index']==3*g+1
        a={k:attr(j,buf,i) for k,i in prim['attributes'].items()}
        assert all(np.isfinite(u).all() for u in a.values())
        idx=attr(j,buf,prim['indices']).reshape(-1,3)
        assert idx.max()<len(a['POSITION'])
        for key,ref in [('POSITION',P),('NORMAL',N)]:
            assert a[key][idx].tobytes()==ref[I].tobytes(),n
            geom.update(a[key][idx].tobytes())
        for arr in [idx,*a.values()]:mesh.update(arr.tobytes())
        uv=a['TEXCOORD_0'];tan=a['TANGENT']
        assert uv.min()>=0 and uv.max()<=1 and np.all(np.abs(tan[:,3])==1)
        assert np.max(abs(np.linalg.norm(tan[:,:3],axis=1)-1))<.001
        assert np.max(abs(np.sum(tan[:,:3]*a['NORMAL'],axis=1)))<.001
        fuv=uv[idx].astype(float)
        assert (np.linalg.det(fuv[:,1:]-fuv[:,0,None])!=0).all()
        total+=len(P);triangles+=len(idx);vertex+=len(uv)
        if variant=='A':reports.append([n,n[:3],len(P),len(uv),len(idx),maps[g*3][0].split('_')[0],'RobeCu' if n[:3] in ['R06','R07','R09'] else maps[g*3][0].split('_')[0],'相同','相同'])
    assert triangles==449940
    versions[variant]=dict(file=fn.name,sha256=sha(fn),bytes=fn.stat().st_size,expandedPositionNormal=geom.hexdigest(),allMeshBytes=mesh.hexdigest(),embeddedTextures=maps)
assert versions['A']['allMeshBytes']==versions['B']['allMeshBytes']
report=dict(meshes=39,triangles=triangles,originalVertices=total,verticesGLB=vertex,geometryAndNormalsEqualToR22PerTriangle=True,identicalABGeometry=True,
            textureWidth=2048,textureHeight=2048,tangentFrames='unit and orthogonal within 0.001',zeroAreaUV=0,sourceR22=sha(old/'未羊坐像_A.glb'),variants=versions)
(out/'复核/导出检查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
with (out/'复核/网格与贴图.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['部件名','编号','R2.2 顶点','展开后顶点','三角形','主案图集','对照图集','逐三角面坐标','逐三角面法线']);w.writerows(reports)
print('Mesh verification passed',vertex,triangles)
