"""Verify the actual browser payload, geometry of both variants and R02 correspondence."""
from pathlib import Path
import struct,base64,hashlib,json,math,csv
from collections import Counter
root=Path(__file__).resolve().parents[1]
web=root.parent/'06_网页'
def sha(data):return hashlib.sha256(data).hexdigest()
def model(path):
    b=path.read_bytes()
    assert struct.unpack_from('<4sII',b)==(b'glTF',2,len(b))
    size=struct.unpack_from('<I',b,12)[0];doc=json.loads(b[20:20+size]);base=28+size
    def read(n):
        item=doc['accessors'][n];view=doc['bufferViews'][item['bufferView']]
        pos=base+view.get('byteOffset',0)+item.get('byteOffset',0)
        tp={5121:'B',5123:'H',5125:'I',5126:'f'}[item['componentType']]
        width={'VEC3':3,'SCALAR':1}[item['type']]
        assert view.get('byteStride',0) in (0,struct.calcsize('<'+tp*width))
        return b[pos:pos+struct.calcsize('<'+tp*width)*item['count']],tp
    objects={}
    for node in doc['nodes']:
        assert 'mesh' in node and not {'rotation','matrix','scale','translation'}.intersection(node)
        name=node['name'];part=node['extras']['part']
        assert part==name[:3] and name not in objects
        mesh=doc['meshes'][node['mesh']]
        assert len(mesh['primitives'])==1
        p=mesh['primitives'][0]
        positions,_=read(p['attributes']['POSITION']);normals,_=read(p['attributes']['NORMAL'])
        idx,it=read(p['indices'])
        verts=list(struct.iter_unpack('<fff',positions));ind=struct.unpack('<'+str(len(idx)//struct.calcsize(it))+it,idx)
        assert all(math.isfinite(v) for pt in verts for v in pt)
        assert max(ind)<len(verts) and len(ind)%3==0
        assert all(abs(math.hypot(*v)-1)<.001 for v in struct.iter_unpack('<fff',normals))
        mat=doc['materials'][p['material']]
        objects[name]={'part':part,'mat':mat['name'],'geometry':sha(positions+normals+idx),'triangles':len(ind)//3,'verts':len(verts)}
        if part=='R02':objects[name]['pos']=verts
    return objects,sha(b)
A,sa=model(root/'未羊坐像_A.glb');B,sb=model(root/'未羊坐像_B.glb')
probe,_=model(root/'process'/'R02.glb')
assert set(A)==set(B)
assert all(A[k]['geometry']==B[k]['geometry'] for k in A)
changed=[n for n in A if A[n]['mat']!=B[n]['mat']]
assert set(changed)=={n for n in A if n[:3] in ['R06','R07','R09']}
assert all(A[n]['mat']=='stone' and B[n]['mat']=='copper' for n in changed)
h=json.loads((root/'process'/'horns.json').read_text())
def points(v):return sorted((round(a,6),round(b,6),round(c,6)) for a,b,c in v)
for r in h['horns']:
    name=r['name'];m=A[name]
    assert sha(json.dumps(r['rings']).encode())==r['sha256']
    assert m['geometry']==probe[name]['geometry']
    assert points(m['pos'])==points((v[0],v[2],-v[1]) for v in r['vertices'])
    assert m['triangles']==len(r['triangles'])
js=(web/'model.js').read_text()
assert sha(base64.b64decode(js.split('window.YANG="')[1].split('"')[0]))==sa
assert json.loads(js.split('window.HORNS=')[1].split(';\nwindow.YANG')[0])==h
assert all(int(row[k])==0 for row in list(csv.reader((root/'复核'/'网格检查.csv').open(encoding='utf-8-sig')))[1:] for k in [4,5,6,7])
assert len(set(n[:3] for n in A))==12
stats={'meshes':len(A),'verticesGLB':sum(o['verts'] for o in A.values()),'triangles':sum(o['triangles'] for o in A.values()),'A':sa,'B':sb,'changed_materials':changed,'identical_geometry':True,'probe_and_final_horns_equal':True,'webgl_bytes_match':True}
print(stats)
(root/'复核'/'导出检查.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2))
with (root/'部件映射表.csv').open('w',encoding='utf-8-sig',newline='') as fp:
    cw=csv.writer(fp)
    cw.writerow(['部件','名称','R2.0图号','证据表部位','建模模块','A材质','B材质','三角形','网格列表','图面约束','推定','来源编号'])
    def rows(path):
        with (root.parent/'04_复核'/path).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
    ids={r[0]:r[4].split() for r in rows('逐项比对.csv')}
    for i,lab,code,fig,_,basis,hyp,aa,bb,_ in rows('拟建部件与方案表.csv'):
        if i=='R13':continue
        mod=['','head','horns','head','head','head','robe','arms','arms','robe','plinth','plinth','plinth'][int(i[-2:])]+'.py'
        objs=sorted(n for n in A if n[:3]==i)
        cw.writerow([i,lab,fig,code,mod,aa,bb,sum(A[n]['triangles'] for n in objs),' '.join(objs),basis,hyp,' '.join(sorted(set(s for c in code.split() for s in ids[c])))])

